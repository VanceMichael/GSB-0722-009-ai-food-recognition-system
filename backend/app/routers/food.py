import os
import uuid
from typing import List
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from PIL import Image
import io
from app.database import get_db
from app.models import RecognitionHistory, UserCorrection
from app.schemas import (
    RecognitionResult,
    NutritionInfo,
    SimilarFood,
    HistoryResponse,
    CorrectionRequest,
    CorrectionResponse,
    CorrectionRecord,
    FoodDetail
)
from app.utils.food_recognizer import food_recognizer, get_food_info, get_all_foods

router = APIRouter()

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "/app/uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(os.path.join(UPLOAD_DIR, "images"), exist_ok=True)


def _build_correction_record(corr: UserCorrection) -> CorrectionRecord:
    return CorrectionRecord(
        id=corr.id,
        previous_name=corr.original_name or "",
        corrected_name=corr.corrected_name or "",
        corrected_cuisine=corr.corrected_cuisine,
        corrected_ingredients=corr.corrected_ingredients,
        feedback=corr.feedback,
        created_at=corr.created_at,
    )


@router.post("/recognize", response_model=RecognitionResult)
async def recognize_food(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")

        food_name, confidence = food_recognizer.recognize(image)

        food_info = get_food_info(food_name)

        if food_info is None:
            fallback_info = get_food_info("宫保鸡丁")
            if fallback_info is None:
                raise HTTPException(status_code=500, detail="Food database error")
            food_info = {
                "name": food_name,
                "cuisine": "未知菜系",
                "ingredients": "食材信息待补充",
                "calories": fallback_info.get("calories", 250.0),
                "protein": fallback_info.get("protein", 15.0),
                "carbs": fallback_info.get("carbs", 20.0),
                "fat": fallback_info.get("fat", 10.0),
                "fiber": fallback_info.get("fiber", 2.0),
                "sodium": fallback_info.get("sodium", 400.0),
                "recipe": "暂无详细做法",
                "tags": [],
                "similar_foods": []
            }

        resolved_name = food_info.get("name", food_name)

        file_ext = os.path.splitext(file.filename)[1] or ".jpg"
        image_filename = f"{uuid.uuid4()}{file_ext}"
        image_path = os.path.join(UPLOAD_DIR, "images", image_filename)
        image.save(image_path)

        history = RecognitionHistory(
            image_path=image_path,
            food_name=resolved_name,
            cuisine=food_info.get("cuisine"),
            ingredients=food_info.get("ingredients"),
            calories=food_info.get("calories", 0),
            protein=food_info.get("protein", 0),
            carbs=food_info.get("carbs", 0),
            fat=food_info.get("fat", 0),
            fiber=food_info.get("fiber", 0),
            sodium=food_info.get("sodium", 0),
            recipe=food_info.get("recipe"),
            confidence=confidence,
            original_food_name=resolved_name,
            original_confidence=confidence,
        )
        db.add(history)
        db.commit()
        db.refresh(history)

        similar_foods_list = [
            SimilarFood(
                name=sf["name"],
                similarity=sf["similarity"],
                cuisine=sf.get("cuisine")
            )
            for sf in food_info.get("similar_foods", [])
        ]

        return RecognitionResult(
            history_id=history.id,
            food_name=resolved_name,
            cuisine=food_info.get("cuisine"),
            ingredients=food_info.get("ingredients"),
            nutrition=NutritionInfo(
                calories=food_info.get("calories", 0),
                protein=food_info.get("protein", 0),
                carbs=food_info.get("carbs", 0),
                fat=food_info.get("fat", 0),
                fiber=food_info.get("fiber", 0),
                sodium=food_info.get("sodium", 0)
            ),
            recipe=food_info.get("recipe"),
            similar_foods=similar_foods_list,
            confidence=confidence
        )

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Recognition error: {str(e)}")


@router.get("/history", response_model=List[HistoryResponse])
async def get_history(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    histories = db.query(RecognitionHistory).order_by(
        RecognitionHistory.created_at.desc()
    ).offset(skip).limit(limit).all()

    result: List[HistoryResponse] = []
    for h in histories:
        correction_count = len(h.corrections)
        last_corrected_at = None
        if correction_count > 0:
            last_corr = h.corrections[-1]
            last_corrected_at = last_corr.created_at

        result.append(HistoryResponse(
            id=h.id,
            food_name=h.food_name,
            cuisine=h.cuisine,
            ingredients=h.ingredients,
            calories=h.calories,
            confidence=h.confidence,
            is_corrected=h.is_corrected,
            original_food_name=h.original_food_name or h.food_name,
            original_confidence=h.original_confidence if h.original_confidence is not None else h.confidence,
            correction_count=correction_count,
            last_corrected_at=last_corrected_at,
            created_at=h.created_at,
        ))
    return result


@router.get("/history/{history_id}", response_model=FoodDetail)
async def get_history_detail(
    history_id: int,
    db: Session = Depends(get_db)
):
    history = db.query(RecognitionHistory).filter(
        RecognitionHistory.id == history_id
    ).first()
    if not history:
        raise HTTPException(status_code=404, detail="History not found")

    correction_records = [_build_correction_record(c) for c in history.corrections]
    correction_count = len(correction_records)
    last_corrected_at = correction_records[-1].created_at if correction_records else None
    last_correction = correction_records[-1] if correction_records else None

    return FoodDetail(
        id=history.id,
        food_name=history.food_name,
        cuisine=history.cuisine,
        ingredients=history.ingredients,
        calories=history.calories,
        protein=history.protein,
        carbs=history.carbs,
        fat=history.fat,
        fiber=history.fiber,
        sodium=history.sodium,
        recipe=history.recipe,
        confidence=history.confidence,
        is_corrected=history.is_corrected,
        original_food_name=history.original_food_name or history.food_name,
        original_confidence=history.original_confidence if history.original_confidence is not None else history.confidence,
        correction_count=correction_count,
        last_corrected_at=last_corrected_at,
        last_correction=last_correction,
        corrections=correction_records,
        created_at=history.created_at,
    )


@router.get("/images/{filename}")
async def get_image(filename: str):
    image_path = os.path.join(UPLOAD_DIR, "images", filename)
    if not os.path.exists(image_path):
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(image_path)


@router.post("/correct", response_model=CorrectionResponse)
async def correct_recognition(
    correction: CorrectionRequest,
    db: Session = Depends(get_db)
):
    history = db.query(RecognitionHistory).filter(
        RecognitionHistory.id == correction.history_id
    ).first()

    if not history:
        raise HTTPException(status_code=404, detail="History not found")

    previous_name = history.food_name

    if history.original_food_name is None:
        history.original_food_name = history.original_prediction or previous_name
    if history.original_confidence is None:
        history.original_confidence = history.confidence

    user_correction = UserCorrection(
        history_id=correction.history_id,
        original_name=previous_name,
        corrected_name=correction.corrected_name,
        corrected_cuisine=correction.corrected_cuisine,
        corrected_ingredients=correction.corrected_ingredients,
        feedback=correction.feedback
    )
    db.add(user_correction)

    history.is_corrected = True
    if correction.corrected_name:
        history.food_name = correction.corrected_name
    if correction.corrected_cuisine:
        history.cuisine = correction.corrected_cuisine
    if correction.corrected_ingredients:
        history.ingredients = correction.corrected_ingredients

    db.commit()
    db.refresh(user_correction)

    correction_count = db.query(UserCorrection).filter(
        UserCorrection.history_id == correction.history_id
    ).count()

    return CorrectionResponse(
        id=user_correction.id,
        history_id=correction.history_id,
        previous_name=previous_name,
        corrected_name=correction.corrected_name or previous_name,
        corrected_cuisine=correction.corrected_cuisine,
        corrected_ingredients=correction.corrected_ingredients,
        feedback=correction.feedback,
        correction_count=correction_count,
        created_at=user_correction.created_at
    )


@router.delete("/history/{history_id}")
async def delete_history(
    history_id: int,
    db: Session = Depends(get_db)
):
    history = db.query(RecognitionHistory).filter(
        RecognitionHistory.id == history_id
    ).first()

    if not history:
        raise HTTPException(status_code=404, detail="History not found")

    try:
        if history.image_path and os.path.exists(history.image_path):
            os.remove(history.image_path)
    except Exception:
        pass

    db.query(UserCorrection).filter(
        UserCorrection.history_id == history_id
    ).delete()

    db.delete(history)
    db.commit()

    return {"message": "History deleted successfully"}

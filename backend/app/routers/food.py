import os
import uuid
from typing import List, Optional, Tuple
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select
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
    FoodDetail,
)
from app.utils.food_recognizer import food_recognizer, get_food_info

router = APIRouter()

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "/app/uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(os.path.join(UPLOAD_DIR, "images"), exist_ok=True)


def _ordered_corrections(history: RecognitionHistory) -> List[UserCorrection]:
    corrections = list(history.corrections or [])
    corrections.sort(key=lambda c: (c.created_at, c.id))
    return corrections


def _compute_current_state(history: RecognitionHistory) -> Tuple[str, Optional[str], Optional[str]]:
    name = history.food_name
    cuisine = history.cuisine
    ingredients = history.ingredients

    for correction in _ordered_corrections(history):
        if correction.corrected_name:
            name = correction.corrected_name
        if correction.corrected_cuisine is not None:
            cuisine = correction.corrected_cuisine
        if correction.corrected_ingredients is not None:
            ingredients = correction.corrected_ingredients

    return name, cuisine, ingredients


def _recover_original_name(history: RecognitionHistory) -> str:
    corrections = _ordered_corrections(history)
    if corrections:
        first = corrections[0]
        if first.previous_name:
            return first.previous_name
    return history.food_name


def _build_history_response(history: RecognitionHistory) -> HistoryResponse:
    corrections = _ordered_corrections(history)
    current_name, current_cuisine, current_ingredients = _compute_current_state(history)
    original_name = _recover_original_name(history)
    last_correction = corrections[-1] if corrections else None

    return HistoryResponse(
        id=history.id,
        food_name=current_name,
        original_food_name=original_name,
        cuisine=current_cuisine,
        ingredients=current_ingredients,
        calories=history.calories,
        confidence=history.confidence,
        is_corrected=bool(corrections),
        correction_count=len(corrections),
        last_corrected_name=last_correction.corrected_name if last_correction else None,
        last_corrected_at=last_correction.created_at if last_correction else None,
        created_at=history.created_at,
    )


def _build_food_detail(history: RecognitionHistory) -> FoodDetail:
    base = _build_history_response(history)
    corrections = _ordered_corrections(history)
    last_correction = corrections[-1] if corrections else None

    return FoodDetail(
        **base.model_dump(),
        protein=history.protein,
        carbs=history.carbs,
        fat=history.fat,
        fiber=history.fiber,
        sodium=history.sodium,
        recipe=history.recipe,
        original_cuisine=history.cuisine,
        original_ingredients=history.ingredients,
        corrections=[CorrectionRecord.model_validate(c) for c in corrections],
        last_correction=CorrectionRecord.model_validate(last_correction) if last_correction else None,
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

        file_ext = os.path.splitext(file.filename)[1] or ".jpg"
        image_filename = f"{uuid.uuid4()}{file_ext}"
        image_path = os.path.join(UPLOAD_DIR, "images", image_filename)
        image.save(image_path)

        history = RecognitionHistory(
            image_path=image_path,
            food_name=food_info.get("name", food_name),
            cuisine=food_info.get("cuisine"),
            ingredients=food_info.get("ingredients"),
            calories=food_info.get("calories", 0),
            protein=food_info.get("protein", 0),
            carbs=food_info.get("carbs", 0),
            fat=food_info.get("fat", 0),
            fiber=food_info.get("fiber", 0),
            sodium=food_info.get("sodium", 0),
            recipe=food_info.get("recipe"),
            confidence=confidence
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
            food_name=food_info.get("name", food_name),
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
    histories = (
        db.query(RecognitionHistory)
        .options(selectinload(RecognitionHistory.corrections))
        .order_by(RecognitionHistory.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [_build_history_response(h) for h in histories]


@router.get("/history/{history_id}", response_model=FoodDetail)
async def get_history_detail(
    history_id: int,
    db: Session = Depends(get_db)
):
    stmt = (
        select(RecognitionHistory)
        .options(selectinload(RecognitionHistory.corrections))
        .where(RecognitionHistory.id == history_id)
        .limit(1)
    )
    history = db.execute(stmt).scalars().first()
    if not history:
        raise HTTPException(status_code=404, detail="History not found")
    return _build_food_detail(history)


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
    stmt = (
        select(RecognitionHistory)
        .options(selectinload(RecognitionHistory.corrections))
        .where(RecognitionHistory.id == correction.history_id)
        .limit(1)
    )
    history = db.execute(stmt).scalars().first()

    if not history:
        raise HTTPException(status_code=404, detail="History not found")

    corrected_name = correction.corrected_name.strip()
    if not corrected_name:
        raise HTTPException(status_code=400, detail="corrected_name must not be empty")

    corrected_cuisine = correction.corrected_cuisine
    if corrected_cuisine is not None:
        corrected_cuisine = corrected_cuisine.strip() or None

    corrected_ingredients = correction.corrected_ingredients
    if corrected_ingredients is not None:
        corrected_ingredients = corrected_ingredients.strip() or None

    feedback = correction.feedback
    if feedback is not None:
        feedback = feedback.strip() or None

    previous_name, previous_cuisine, previous_ingredients = _compute_current_state(history)

    user_correction = UserCorrection(
        history_id=correction.history_id,
        previous_name=previous_name,
        previous_cuisine=previous_cuisine,
        previous_ingredients=previous_ingredients,
        corrected_name=corrected_name,
        corrected_cuisine=corrected_cuisine,
        corrected_ingredients=corrected_ingredients,
        feedback=feedback,
    )
    db.add(user_correction)
    db.commit()
    db.refresh(user_correction)

    current_name, _current_cuisine, _current_ingredients = _compute_current_state(history)
    correction_count = len(_ordered_corrections(history))

    return CorrectionResponse(
        correction=CorrectionRecord.model_validate(user_correction),
        correction_count=correction_count,
        is_corrected=True,
        current_food_name=current_name,
        last_corrected_at=user_correction.created_at,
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

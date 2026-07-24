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
    FoodDetail
)
from app.utils.food_recognizer import food_recognizer, get_food_info, get_all_foods

router = APIRouter()

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "/app/uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(os.path.join(UPLOAD_DIR, "images"), exist_ok=True)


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
            confidence=confidence,
            original_prediction=food_info.get("name", food_name),
            original_confidence=confidence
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
    histories = db.query(RecognitionHistory).order_by(
        RecognitionHistory.created_at.desc()
    ).offset(skip).limit(limit).all()
    return histories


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

    # corrections 关系已按发生时间排序，后端在此组装纠正状态，前端无需自行推断。
    corrections = list(history.corrections)

    # 升级前的旧记录可能把“第一次纠正后的菜名”误存进 original_prediction，
    # 且 original_confidence 为空。最早一条纠正的 original_name 一定是模型最初的
    # 预测；confidence 在纠正流程中从不改动，仍是最初的置信度，据此回填。
    original_prediction = history.original_prediction
    if corrections:
        original_prediction = corrections[0].original_name
    if original_prediction is None:
        original_prediction = history.food_name
    original_confidence = (
        history.original_confidence
        if history.original_confidence is not None
        else history.confidence
    )

    return FoodDetail(
        id=history.id,
        food_name=history.food_name,
        cuisine=history.cuisine,
        ingredients=history.ingredients,
        calories=history.calories,
        confidence=history.confidence,
        is_corrected=history.is_corrected,
        created_at=history.created_at,
        protein=history.protein,
        carbs=history.carbs,
        fat=history.fat,
        fiber=history.fiber,
        sodium=history.sodium,
        recipe=history.recipe,
        original_prediction=original_prediction,
        original_confidence=original_confidence,
        correction_count=len(corrections),
        last_correction=corrections[-1] if corrections else None,
        corrections=corrections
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

    # 记录本次纠正前的展示名称，作为这条纠正记录的“原始值”，用于逐次追溯。
    name_before_correction = history.food_name

    user_correction = UserCorrection(
        history_id=correction.history_id,
        original_name=name_before_correction,
        corrected_name=correction.corrected_name,
        corrected_cuisine=correction.corrected_cuisine,
        corrected_ingredients=correction.corrected_ingredients,
        feedback=correction.feedback
    )
    db.add(user_correction)

    history.is_corrected = True
    # original_prediction / original_confidence 只在识别时写入，纠正过程中绝不覆盖，
    # 以保证始终能看到模型最初识别成了什么。为兼容历史数据，仅在缺失时回填一次。
    if history.original_prediction is None:
        history.original_prediction = name_before_correction
    if history.original_confidence is None:
        history.original_confidence = history.confidence
    if correction.corrected_name:
        history.food_name = correction.corrected_name
    if correction.corrected_cuisine:
        history.cuisine = correction.corrected_cuisine
    if correction.corrected_ingredients:
        history.ingredients = correction.corrected_ingredients

    db.commit()
    db.refresh(user_correction)

    return CorrectionResponse(
        id=user_correction.id,
        original_name=name_before_correction,
        corrected_name=correction.corrected_name or name_before_correction,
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

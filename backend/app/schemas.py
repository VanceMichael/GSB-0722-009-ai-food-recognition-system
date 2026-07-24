from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime


class NutritionInfo(BaseModel):
    calories: float
    protein: float
    carbs: float
    fat: float
    fiber: float
    sodium: float


class SimilarFood(BaseModel):
    name: str
    similarity: float
    cuisine: Optional[str]


class RecognitionResult(BaseModel):
    history_id: int
    food_name: str
    cuisine: Optional[str]
    ingredients: Optional[str]
    nutrition: NutritionInfo
    recipe: Optional[str]
    similar_foods: List[SimilarFood]
    confidence: float


class HistoryResponse(BaseModel):
    id: int
    food_name: str
    cuisine: Optional[str]
    ingredients: Optional[str]
    calories: float
    confidence: float
    is_corrected: bool
    created_at: datetime

    class Config:
        from_attributes = True


class CorrectionRequest(BaseModel):
    history_id: int
    corrected_name: Optional[str]
    corrected_cuisine: Optional[str]
    corrected_ingredients: Optional[str]
    feedback: Optional[str]


class CorrectionRecord(BaseModel):
    """单条用户纠正记录，按发生时间返回，可用于追溯每一次纠正。"""
    id: int
    original_name: Optional[str]
    corrected_name: Optional[str]
    corrected_cuisine: Optional[str]
    corrected_ingredients: Optional[str]
    feedback: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class CorrectionResponse(BaseModel):
    id: int
    original_name: str
    corrected_name: str
    created_at: datetime

    class Config:
        from_attributes = True


class FoodDetail(HistoryResponse):
    protein: float
    carbs: float
    fat: float
    fiber: float
    sodium: float
    recipe: Optional[str]
    # 原始预测信息：识别时确定，之后不随纠正改变。
    original_prediction: Optional[str]
    original_confidence: Optional[float]
    # 后端组装好的纠正状态，前端直接使用，无需自行推断。
    correction_count: int
    last_correction: Optional[CorrectionRecord]
    corrections: List[CorrectionRecord]

    class Config:
        from_attributes = True

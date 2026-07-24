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


class CorrectionRecord(BaseModel):
    id: int
    previous_name: str
    previous_cuisine: Optional[str]
    previous_ingredients: Optional[str]
    corrected_name: str
    corrected_cuisine: Optional[str]
    corrected_ingredients: Optional[str]
    feedback: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class HistoryResponse(BaseModel):
    id: int
    food_name: str
    original_food_name: str
    cuisine: Optional[str]
    ingredients: Optional[str]
    calories: float
    confidence: float
    is_corrected: bool
    correction_count: int
    last_corrected_name: Optional[str]
    last_corrected_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class CorrectionRequest(BaseModel):
    history_id: int
    corrected_name: str
    corrected_cuisine: Optional[str] = None
    corrected_ingredients: Optional[str] = None
    feedback: Optional[str] = None


class CorrectionResponse(BaseModel):
    correction: CorrectionRecord
    correction_count: int
    is_corrected: bool
    current_food_name: str
    last_corrected_at: datetime


class FoodDetail(HistoryResponse):
    protein: float
    carbs: float
    fat: float
    fiber: float
    sodium: float
    recipe: Optional[str]
    original_cuisine: Optional[str]
    original_ingredients: Optional[str]
    corrections: List[CorrectionRecord]
    last_correction: Optional[CorrectionRecord]

    class Config:
        from_attributes = True

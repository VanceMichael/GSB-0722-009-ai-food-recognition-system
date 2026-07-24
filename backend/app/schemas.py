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
    cuisine: Optional[str]
    ingredients: Optional[str]
    calories: float
    confidence: float
    is_corrected: bool
    original_food_name: str
    original_confidence: float
    correction_count: int
    last_corrected_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class CorrectionRequest(BaseModel):
    history_id: int
    corrected_name: Optional[str]
    corrected_cuisine: Optional[str]
    corrected_ingredients: Optional[str]
    feedback: Optional[str]


class CorrectionResponse(BaseModel):
    id: int
    history_id: int
    previous_name: str
    corrected_name: str
    corrected_cuisine: Optional[str]
    corrected_ingredients: Optional[str]
    feedback: Optional[str]
    correction_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class FoodDetail(BaseModel):
    id: int
    food_name: str
    cuisine: Optional[str]
    ingredients: Optional[str]
    calories: float
    protein: float
    carbs: float
    fat: float
    fiber: float
    sodium: float
    recipe: Optional[str]
    confidence: float
    is_corrected: bool
    original_food_name: str
    original_confidence: float
    correction_count: int
    last_corrected_at: Optional[datetime]
    last_correction: Optional[CorrectionRecord]
    corrections: List[CorrectionRecord]
    created_at: datetime

    class Config:
        from_attributes = True

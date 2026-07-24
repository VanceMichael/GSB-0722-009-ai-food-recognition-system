from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
import datetime


class RecognitionHistory(Base):
    __tablename__ = "recognition_history"

    id = Column(Integer, primary_key=True, index=True)
    image_path = Column(String(500), nullable=False)
    food_name = Column(String(100), nullable=False)
    cuisine = Column(String(100))
    ingredients = Column(Text)
    calories = Column(Float, default=0.0)
    protein = Column(Float, default=0.0)
    carbs = Column(Float, default=0.0)
    fat = Column(Float, default=0.0)
    fiber = Column(Float, default=0.0)
    sodium = Column(Float, default=0.0)
    recipe = Column(Text)
    confidence = Column(Float, default=1.0)
    is_corrected = Column(Boolean, default=False)
    # 原始预测与原始置信度：识别时写入一次，之后任何纠正都不再改动，保证可追溯。
    original_prediction = Column(String(100))
    original_confidence = Column(Float)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    corrections = relationship(
        "UserCorrection",
        back_populates="history",
        order_by="UserCorrection.created_at, UserCorrection.id",
    )


class UserCorrection(Base):
    __tablename__ = "user_corrections"

    id = Column(Integer, primary_key=True, index=True)
    history_id = Column(Integer, ForeignKey("recognition_history.id"))
    original_name = Column(String(100))
    corrected_name = Column(String(100))
    corrected_cuisine = Column(String(100))
    corrected_ingredients = Column(Text)
    feedback = Column(Text)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    history = relationship("RecognitionHistory", back_populates="corrections")

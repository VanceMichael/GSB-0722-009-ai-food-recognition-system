from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict
from app.database import get_db
from app.schemas import SimilarFood, NutritionInfo
from app.utils.food_recognizer import get_all_foods, get_food_info, get_similar_foods

router = APIRouter()


@router.get("/foods")
async def get_food_list(
    db: Session = Depends(get_db)
) -> List[Dict]:
    foods = get_all_foods()
    result = []
    for name, info in foods.items():
        result.append({
            "name": name,
            "cuisine": info.get("cuisine"),
            "calories": info.get("calories", 0),
            "tags": info.get("tags", [])
        })
    return result


@router.get("/foods/{food_name}")
async def get_food_detail(
    food_name: str
) -> Dict:
    food_info = get_food_info(food_name)
    if not food_info:
        raise HTTPException(status_code=404, detail="Food not found")

    similar = get_similar_foods(food_name)
    similar_foods = [
        SimilarFood(
            name=sf["name"],
            similarity=sf["similarity"],
            cuisine=sf.get("cuisine")
        )
        for sf in similar
    ]

    return {
        "name": food_info.get("name", food_name),
        "cuisine": food_info.get("cuisine"),
        "ingredients": food_info.get("ingredients"),
        "nutrition": NutritionInfo(
            calories=food_info.get("calories", 0),
            protein=food_info.get("protein", 0),
            carbs=food_info.get("carbs", 0),
            fat=food_info.get("fat", 0),
            fiber=food_info.get("fiber", 0),
            sodium=food_info.get("sodium", 0)
        ),
        "recipe": food_info.get("recipe"),
        "tags": food_info.get("tags", []),
        "similar_foods": similar_foods
    }


@router.get("/similar/{food_name}")
async def get_similar(
    food_name: str,
    db: Session = Depends(get_db)
) -> List[SimilarFood]:
    similar = get_similar_foods(food_name)
    return [
        SimilarFood(
            name=sf["name"],
            similarity=sf["similarity"],
            cuisine=sf.get("cuisine")
        )
        for sf in similar
    ]


@router.get("/search")
async def search_foods(
    keyword: str,
    db: Session = Depends(get_db)
) -> List[Dict]:
    foods = get_all_foods()
    keyword_lower = keyword.lower()
    result = []

    for name, info in foods.items():
        if (keyword_lower in name.lower() or
            keyword_lower in (info.get("cuisine") or "").lower() or
            keyword_lower in (info.get("ingredients") or "").lower()):
            result.append({
                "name": name,
                "cuisine": info.get("cuisine"),
                "calories": info.get("calories", 0),
                "tags": info.get("tags", [])
            })

    return result

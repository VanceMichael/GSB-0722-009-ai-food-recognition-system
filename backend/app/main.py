from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.database import init_db
from app.routers import food, database
from app.utils.food_recognizer import food_recognizer


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    food_recognizer.initialize()
    yield


app = FastAPI(
    title="AI菜品识别系统",
    description="基于AI的菜品识别系统，支持图片识别、营养分析、做法查询等功能",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(food.router, prefix="/api/food", tags=["菜品识别"])
app.include_router(database.router, prefix="/api/database", tags=["菜品数据库"])


@app.get("/")
async def root():
    return {"message": "AI菜品识别系统 API", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}

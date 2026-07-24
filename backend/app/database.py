import os
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from contextlib import contextmanager

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/food_recognition.db")

if not DATABASE_URL.startswith("sqlite://"):
    DATABASE_URL = DATABASE_URL.replace("+aiosqlite", "").replace("+asyncpg", "")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    Base.metadata.create_all(bind=engine)
    _ensure_columns()
    _backfill_original_prediction()


def _ensure_columns():
    """为已存在的表补齐新增列（轻量迁移，避免引入第三方迁移工具）。

    create_all 不会为已存在的表添加新列，这里针对可追溯改造新增的
    original_confidence 做一次幂等补列，保证旧数据库也能正常读写。
    """
    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()
    if "recognition_history" not in existing_tables:
        return
    columns = {col["name"] for col in inspector.get_columns("recognition_history")}
    if "original_confidence" not in columns:
        with engine.begin() as conn:
            conn.execute(text(
                "ALTER TABLE recognition_history ADD COLUMN original_confidence FLOAT"
            ))


def _backfill_original_prediction():
    """一次性修复升级前旧记录的原始预测信息（幂等）。

    旧版纠正逻辑每次都用当前展示名覆盖 original_prediction，导致多次纠正后
    该字段变成“第一次纠正后的菜名”，且 original_confidence 从未写入而为空。
    最早一条纠正的 original_name 一定是模型最初的预测；confidence 在纠正流程中
    从不改动，仍是最初的置信度。据此把两者回填成正确值，让旧记录升级后也能
    显示最初预测与完整纠正顺序。对新数据而言该操作无副作用。
    """
    inspector = inspect(engine)
    if "recognition_history" not in inspector.get_table_names():
        return
    # 延迟导入，避免与 models 形成循环依赖。
    from app.models import RecognitionHistory

    db = SessionLocal()
    try:
        histories = db.query(RecognitionHistory).filter(
            RecognitionHistory.is_corrected.is_(True)
        ).all()
        changed = False
        for history in histories:
            corrections = list(history.corrections)
            if corrections:
                true_original = corrections[0].original_name
                if true_original and history.original_prediction != true_original:
                    history.original_prediction = true_original
                    changed = True
            if history.original_confidence is None and history.confidence is not None:
                history.original_confidence = history.confidence
                changed = True
        if changed:
            db.commit()
    finally:
        db.close()

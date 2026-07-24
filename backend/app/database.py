import os
from sqlalchemy import create_engine, text, inspect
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


def _migrate_db():
    inspector = inspect(engine)
    if "recognition_history" not in inspector.get_table_names():
        return

    existing_columns = {col["name"] for col in inspector.get_columns("recognition_history")}

    added_food_name_col = False
    added_confidence_col = False

    if "original_food_name" not in existing_columns:
        with engine.begin() as conn:
            conn.execute(text(
                "ALTER TABLE recognition_history ADD COLUMN original_food_name VARCHAR(100)"
            ))
        added_food_name_col = True

    if "original_confidence" not in existing_columns:
        with engine.begin() as conn:
            conn.execute(text(
                "ALTER TABLE recognition_history ADD COLUMN original_confidence FLOAT"
            ))
        added_confidence_col = True

    with engine.begin() as conn:
        conn.execute(text(
            "UPDATE recognition_history "
            "SET original_food_name = COALESCE(original_prediction, food_name) "
            "WHERE original_food_name IS NULL"
        ))
        conn.execute(text(
            "UPDATE recognition_history SET original_confidence = confidence "
            "WHERE original_confidence IS NULL"
        ))

        if not added_food_name_col:
            conn.execute(text(
                "UPDATE recognition_history "
                "SET original_food_name = original_prediction "
                "WHERE is_corrected = 1 "
                "AND original_prediction IS NOT NULL "
                "AND original_food_name IS NOT NULL "
                "AND original_food_name != original_prediction"
            ))


def init_db():
    Base.metadata.create_all(bind=engine)
    _migrate_db()

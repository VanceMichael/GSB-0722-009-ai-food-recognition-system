import os
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.orm import sessionmaker, DeclarativeBase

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


def _existing_columns(connection, table_name: str) -> set:
    inspector = inspect(connection)
    if not inspector.has_table(table_name):
        return set()
    return {column["name"] for column in inspector.get_columns(table_name)}


def _add_column_if_missing(connection, table_name: str, column_name: str, column_ddl: str) -> None:
    if column_name not in _existing_columns(connection, table_name):
        connection.execute(text(f"ALTER TABLE {table_name} ADD COLUMN {column_ddl}"))


def ensure_schema() -> None:
    Base.metadata.create_all(bind=engine)
    with engine.begin() as conn:
        _add_column_if_missing(
            conn, "user_corrections", "previous_name", "previous_name VARCHAR(100)"
        )
        _add_column_if_missing(
            conn, "user_corrections", "previous_cuisine", "previous_cuisine VARCHAR(100)"
        )
        _add_column_if_missing(
            conn, "user_corrections", "previous_ingredients", "previous_ingredients TEXT"
        )

        legacy_columns = _existing_columns(conn, "user_corrections")
        if "original_name" in legacy_columns and "previous_name" in legacy_columns:
            conn.execute(
                text(
                    "UPDATE user_corrections "
                    "SET previous_name = original_name "
                    "WHERE previous_name IS NULL AND original_name IS NOT NULL"
                )
            )


def init_db() -> None:
    ensure_schema()

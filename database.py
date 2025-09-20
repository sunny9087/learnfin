# database.py
import os
import urllib.parse
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from typing import Generator

POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "Aakash%401234")
POSTGRES_DB = os.getenv("POSTGRES_DB", "learnfin")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")

POSTGRES_PASSWORD_QUOTED = urllib.parse.quote_plus(POSTGRES_PASSWORD)

DATABASE_URL = (
    f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD_QUOTED}"
    f"@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
)

# Use future=True so SQLAlchemy 2.0 semantics are consistent
engine = create_engine(DATABASE_URL, future=True, echo=False)

# Declarative Base compatible with Mapped / mapped_column
class Base(DeclarativeBase):
    pass

# Session factory using SQLAlchemy 2.0 style
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

def get_db() -> Generator:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

url = settings.DATABASE_URL
if url.startswith("sqlite:///./"):
    os.makedirs(os.path.dirname(url.removeprefix("sqlite:///")), exist_ok=True)

engine = create_engine(url, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

# Файл базы данных появится прямо в папке backend
SQLALCHEMY_DATABASE_URL = "sqlite:///./prices.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class PriceRecord(Base):
    __tablename__ = "price_records"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, index=True)
    site = Column(String)
    title = Column(String)     # НОВОЕ: Название товара
    price = Column(Float)
    currency = Column(String)  # НОВОЕ: Валюта (₽, $, £)
    date = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)
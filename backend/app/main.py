from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from app.database import SessionLocal, PriceRecord 

# Оставляем только наш ИИ-парсер
from app.parsers.ai_parser import get_price_with_ai

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

class URLRequest(BaseModel):
    url: str

@app.post("/parse")
def parse_url(request: URLRequest):
    db = SessionLocal() 
    
    # Отдаем ссылку нейросети и ждем словарь с данными
    ai_data = get_price_with_ai(request.url)
    
    # Достаем базовый домен для колонки "Магазин" (например, ozon.ru)
    try:
        site_name = request.url.split("/")[2]
    except IndexError:
        site_name = "Неизвестный сайт"

    # Если ошибки нет и цена найдена — сохраняем всё в базу
    if "error" not in ai_data and ai_data.get("price") is not None:
        db_record = PriceRecord(
            url=request.url,
            site=site_name,
            title=ai_data.get("title", "Без названия"),
            price=ai_data.get("price"),
            currency=ai_data.get("currency", "")
        )
        db.add(db_record)
        db.commit()
        db.close()
        
        return {
            "status": "success", 
            "site": site_name, 
            "url": request.url, 
            "title": ai_data.get("title"),
            "price": ai_data.get("price"),
            "currency": ai_data.get("currency")
        }
    
    # Если ИИ вернул ошибку или не нашел цену
    db.close()
    error_msg = ai_data.get("error", "Нейросеть не смогла найти товар или цену на странице. Возможно, сработала защита от ботов.")
    return {"status": "error", "site": site_name, "message": error_msg}

@app.get("/prices")
def get_prices():
    db = SessionLocal()
    records = db.query(PriceRecord).order_by(PriceRecord.date.desc()).all()
    db.close()
    return records
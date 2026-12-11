import json
import httpx
from ..config import settings

MODEL_VERSION = "rules-v1"

async def analyze_text(text: str) -> dict:
    """Use configured OpenAI-compatible API; fall back to transparent keyword rules."""
    if settings.ai_api_url and settings.ai_api_key and settings.ai_model:
        prompt = (
            "متن بازخورد فارسی مشتری را تحلیل کن. فقط JSON معتبر با کلیدهای category, sentiment, priority, summary برگردان. "
            "category یکی از تأخیر ارسال، کیفیت بسته‌بندی، مغایرت سفارش، پشتیبانی، پرداخت، سایر باشد. "
            "sentiment یکی از منفی، خنثی، مثبت و priority یکی از بالا، متوسط، عادی باشد. "
            "علت قطعی را از همبستگی استنباط نکن. متن: " + text
        )
        async with httpx.AsyncClient(timeout=45) as client:
            response = await client.post(
                settings.ai_api_url,
                headers={"Authorization": f"Bearer {settings.ai_api_key}"},
                json={"model": settings.ai_model, "temperature": 0.1,
                      "messages": [{"role": "system", "content": "فقط JSON معتبر خروجی بده."},
                                   {"role": "user", "content": prompt}]},
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            data = json.loads(content[content.find("{"):content.rfind("}") + 1])
            data["model_version"] = settings.ai_model
            return data

    t = text.replace("ي", "ی").replace("ك", "ک")
    rules = {
        "تأخیر ارسال": ["دیر", "تاخیر", "تأخیر", "ارسال", "پیک", "نرسید"],
        "کیفیت بسته‌بندی": ["بسته", "شکسته", "بسته‌بندی", "آسیب"],
        "مغایرت سفارش": ["اشتباه", "مغایرت", "کم بود", "ناقص", "متفاوت"],
        "پشتیبانی": ["پشتیبانی", "پاسخگو", "تماس", "کارشناس"],
        "پرداخت": ["پرداخت", "پول", "هزینه", "درگاه", "بازگشت وجه"],
    }
    scores = {name: sum(word in t for word in words) for name, words in rules.items()}
    category = max(scores, key=scores.get) if max(scores.values(), default=0) else "سایر"
    negative = ["بد", "خراب", "ناراضی", "مشکل", "افتضاح", "دیر", "اشتباه", "نشد"]
    sentiment = "منفی" if any(w in t for w in negative) else "خنثی"
    priority = "بالا" if any(w in t for w in ["فوری", "چندبار", "اصلاً", "اصلا", "پولم"]) else "متوسط" if sentiment == "منفی" else "عادی"
    return {"category": category, "sentiment": sentiment, "priority": priority,
            "summary": "تحلیل مقدماتی مبتنی بر واژه‌نامه؛ برای نتیجه معتبر به بازبینی انسانی نیاز دارد.",
            "model_version": MODEL_VERSION}

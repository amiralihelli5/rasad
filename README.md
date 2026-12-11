# رَصَد | RASAD

نسخه توسعه‌پذیر اولیه سامانه تحلیل بازخورد مشتریان. رابط قبلی HTML/CSS/JavaScript حفظ شده و یک API مبتنی بر Python/FastAPI و پایگاه داده SQL اضافه شده است.

## ساختار

- `index.html`, `css/`, `js/`: رابط کاربری فارسی موجود
- `backend/app/main.py`: مسیرهای API
- `backend/app/models.py`: مدل‌های پایگاه داده
- `backend/app/schemas.py`: قرارداد ورودی و خروجی API
- `backend/app/services/analyzer.py`: اتصال اختیاری به API سازگار با OpenAI و fallback واژه‌نامه‌ای
- `backend/app/config.py`: تنظیمات و متغیرهای محیطی
- `requirements.txt`: وابستگی‌های Python
- `.env.example`: نمونه تنظیمات؛ کلید واقعی را اینجا commit نکنید
- `Dockerfile`, `docker-compose.yml`: اجرای برنامه همراه PostgreSQL

## اجرای محلی بدون Docker

Python 3.11 یا جدیدتر نصب کنید:

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python backend/run.py
```

سپس `http://localhost:8000` را باز کنید. مستندات API در `http://localhost:8000/docs` است. در حالت پیش‌فرض، SQLite برای شروع استفاده می‌شود.

## اجرای PostgreSQL با Docker

```bash
docker compose up --build
```

برای استقرار واقعی، رمز PostgreSQL را عوض کنید و متغیر `DATABASE_URL` را در تنظیمات هاست قرار دهید.

## اتصال هوش مصنوعی

در تنظیمات محیط اجرای سرور، این متغیرها را تنظیم کنید:

- `AI_API_URL`: نشانی کامل endpoint سازگار با `POST .../chat/completions`
- `AI_API_KEY`: کلید محرمانه
- `AI_MODEL`: شناسه مدل

اگر این سه متغیر خالی باشند، تحلیل فقط با قواعد ساده واژه‌نامه‌ای انجام می‌شود و در خروجی با `rules-v1` مشخص است؛ این fallback مدل هوش مصنوعی پیشرفته نیست. سرویس‌های دارای قالب API متفاوت به adapter اختصاصی نیاز دارند.

## مسیرهای API

- `GET /api/health`
- `GET /api/stats`
- `GET /api/feedback`
- `POST /api/feedback`
- `POST /api/feedback/import` (CSV/JSON)
- `POST /api/feedback/{id}/analyze`
- `GET /api/evidence`
- `POST /api/evidence`

## نکات مهم پیش از استفاده واقعی

1. این نسخه اسکلت اجرایی MVP است، نه محصول آماده استقرار سازمانی. احراز هویت، نقش‌ها، محدودسازی نرخ، ثبت ممیزی کامل و پشتیبان‌گیری هنوز باید اضافه و آزمون شوند.
2. داده‌ها را پیش از ارسال به سرویس بیرونی ناشناس‌سازی کنید. شناسه‌های شخصی و اطلاعات حساس مشتری را وارد نکنید.
3. برچسب RED باید با تعریف عملیاتی و بازبینی انسانی استفاده شود؛ ارتباط و جهت اثر دو فیلد جدا هستند.
4. خروجی AI پیشنهاد است، نه تصمیم قطعی. از هم‌بستگی، علیت قطعی نتیجه نگیرید.
5. داده‌های داشبورد فعلی رابط هنوز ممکن است نمایشی/محلی باشند؛ API مستقل است و اتصال کامل همه اجزای UI به API مرحله یکپارچه‌سازی بعدی است.

## GitHub

کل پوشه پروژه را در مخزن قرار دهید، اما `.env`، فایل‌های دیتابیس و کلیدهای واقعی را هرگز آپلود نکنید. GitHub کد را نگهداری می‌کند؛ برای اجرای FastAPI باید آن را روی یک هاست پشتیبان Python مستقر کنید.

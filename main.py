from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import csv, io, json
from pathlib import Path
from .config import settings
from .database import Base, engine, get_db
from . import models, schemas
from .services.analyzer import analyze_text

Base.metadata.create_all(bind=engine)
app = FastAPI(title="RASAD API", version="0.1.0", description="API سامانه رصد بازخورد مشتریان")
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins or ["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "rasad-api", "ai_configured": bool(settings.ai_api_url and settings.ai_api_key and settings.ai_model)}

@app.get("/api/feedback", response_model=list[schemas.FeedbackOut])
def list_feedback(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.Feedback).order_by(models.Feedback.id.desc()).offset(skip).limit(min(limit, 500)).all()

@app.post("/api/feedback", response_model=schemas.FeedbackOut, status_code=201)
def create_feedback(payload: schemas.FeedbackCreate, db: Session = Depends(get_db)):
    row = models.Feedback(**payload.model_dump())
    db.add(row); db.commit(); db.refresh(row)
    return row

@app.post("/api/feedback/import", status_code=201)
async def import_feedback(file: UploadFile = File(...), db: Session = Depends(get_db)):
    raw = await file.read()
    if len(raw) > 10 * 1024 * 1024:
        raise HTTPException(413, "حجم فایل نباید بیشتر از ۱۰ مگابایت باشد.")
    name = (file.filename or "").lower()
    rows = []
    try:
        if name.endswith(".json"):
            data = json.loads(raw.decode("utf-8-sig")); rows = data if isinstance(data, list) else data.get("feedback", [])
        elif name.endswith(".csv"):
            rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
        else:
            raise HTTPException(400, "فقط CSV و JSON پشتیبانی می‌شود.")
    except (UnicodeDecodeError, json.JSONDecodeError, csv.Error) as exc:
        raise HTTPException(400, f"فایل قابل خواندن نیست: {exc}")
    created = 0
    for item in rows:
        text = item.get("text") or item.get("متن بازخورد") or item.get("feedback")
        if not text or not str(text).strip():
            continue
        row = models.Feedback(text=str(text).strip(), type=str(item.get("type", item.get("نوع", "نامشخص"))),
            source=str(item.get("source", item.get("منبع", file.filename))),
            category=str(item.get("category", item.get("موضوع", "بررسی‌نشده"))),
            order_id=str(item.get("order_id")) if item.get("order_id") else None)
        db.add(row); created += 1
    db.commit()
    return {"imported": created, "skipped": len(rows) - created}

@app.post("/api/feedback/{feedback_id}/analyze", response_model=schemas.AnalysisOut)
async def analyze_feedback(feedback_id: int, db: Session = Depends(get_db)):
    row = db.get(models.Feedback, feedback_id)
    if not row: raise HTTPException(404, "بازخورد پیدا نشد.")
    result = await analyze_text(row.text)
    db.add(models.Analysis(feedback_id=row.id, **result)); row.category = result["category"]
    db.commit()
    return result

@app.get("/api/evidence", response_model=list[schemas.EvidenceOut])
def list_evidence(db: Session = Depends(get_db)):
    return db.query(models.EvidenceCase).order_by(models.EvidenceCase.id.desc()).limit(500).all()

@app.post("/api/evidence", response_model=schemas.EvidenceOut, status_code=201)
def create_evidence(payload: schemas.EvidenceCreate, db: Session = Depends(get_db)):
    if not db.get(models.Feedback, payload.feedback_id): raise HTTPException(404, "بازخورد مرجع پیدا نشد.")
    row = models.EvidenceCase(**payload.model_dump()); db.add(row); db.commit(); db.refresh(row)
    return row

@app.get("/api/stats")
def stats(db: Session = Depends(get_db)):
    total = db.query(models.Feedback).count()
    reviewed = db.query(models.Feedback).filter(models.Feedback.reviewed.is_(True)).count()
    evidence = db.query(models.EvidenceCase).count()
    return {"feedback_total": total, "reviewed": reviewed, "pending_review": total-reviewed, "evidence_cases": evidence}

# Serve the existing frontend from the same FastAPI app.
ROOT = Path(__file__).resolve().parents[2]
if (ROOT / "index.html").exists():
    app.mount("/", StaticFiles(directory=str(ROOT), html=True), name="frontend")

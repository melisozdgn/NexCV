import os
import io
from typing import Literal
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field
from app.rag_store import EntryType, add_entry, list_entries, retrieve_relevant_entries
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from app.schemas import ApplicationPackage, TailoredCVData
from app.services.ai_engine import AIEngineError, analyze_and_tailor_cv
from app.services.pdf_builder import build_cv_pdf_bytes
from app.services.pdf_parser import PDFParseError, extract_text_from_pdf_bytes

MAX_FILE_SIZE_BYTES = 3 * 1024 * 1024

app = FastAPI(title="NexCV API")

allowed_origins_env = os.getenv("ALLOWED_ORIGINS", "")
default_origins = ["http://localhost:5173", "http://127.0.0.1:5173", "https://nexcv-mu.vercel.app"]
allowed_origins = [o.strip().rstrip('/') for o in allowed_origins_env.split(',') if o.strip()] or default_origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



class CareerBankCreate(BaseModel):
    title: str = Field(..., min_length=2)
    entry_type: EntryType = "project"
    summary: str = Field(..., min_length=5)
    skills: list[str] = Field(default_factory=list)
    highlights: list[str] = Field(default_factory=list)
    role_or_context: str = ""
    period: str = ""
    entry_id: str | None = None


@app.get("/api/career-bank")
def get_career_bank():
    entries = list_entries()
    return {"count": len(entries), "entries": entries}


@app.post("/api/career-bank", status_code=201)
def create_career_bank_entry(payload: CareerBankCreate):
    created = add_entry(
        title=payload.title,
        entry_type=payload.entry_type,
        summary=payload.summary,
        skills=payload.skills,
        highlights=payload.highlights,
        role_or_context=payload.role_or_context,
        period=payload.period,
        entry_id=payload.entry_id,
    )
    return {"status": "created", "entry": created}


@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/api/tailor", response_model=ApplicationPackage)
async def tailor_application(
    cv_file: UploadFile = File(...),
    job_description: str = Form(..., min_length=20),
    focus_area: str = Form("Auto / Role-Aligned"),
    language: str = Form("auto"),
    tone: str = Form("ats_corporate"),
):
    filename = (cv_file.filename or "").lower()
    if not filename.endswith(".pdf") and cv_file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Lutfen gecerli bir PDF dosyasi yukleyin.")
    file_bytes = await cv_file.read()
    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(status_code=400, detail="PDF dosyasi 3 MB limitini asiyor.")
    try:
        cv_text = extract_text_from_pdf_bytes(file_bytes)
        retrieved_entries = retrieve_relevant_entries(job_description, top_k=3)
        return analyze_and_tailor_cv(
            cv_text=cv_text,
            job_description=job_description,
            focus_area=focus_area,
            language=language,
            tone=tone,
            career_bank_entries=retrieved_entries,
        )
    except PDFParseError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except AIEngineError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

@app.post("/api/export-pdf")
async def export_tailored_cv_pdf(cv_data: TailoredCVData):
    pdf_bytes = build_cv_pdf_bytes(cv_data)
    safe_name = "".join(c if c.isalnum() or c in ("_", "-") else "_" for c in cv_data.full_name.strip()) or "Tailored_CV"
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}_Tailored.pdf"'},
    )
from app.email_routes import router as email_router
app.include_router(email_router)

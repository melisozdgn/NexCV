import os
import io
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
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
)@app.get("/health")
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
        return analyze_and_tailor_cv(
            cv_text=cv_text,
            job_description=job_description,
            focus_area=focus_area,
            language=language,
            tone=tone,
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

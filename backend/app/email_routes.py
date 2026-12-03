from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.email_store import create_email, delete_email, get_email, list_emails, send_approved_email, update_email

router = APIRouter()

class EmailDraftCreate(BaseModel):
    company_name: str | None = None
    recipient: str = Field(..., min_length=3)
    subject: str = Field(..., min_length=1)
    body: str = Field(..., min_length=1)

class EmailDraftUpdate(BaseModel):
    company_name: str | None = None
    recipient: str | None = None
    subject: str | None = None
    body: str | None = None

@router.get("/api/emails")
def get_email_submissions():
    items = list_emails()
    return {"count": len(items), "emails": items}

@router.post("/api/emails", status_code=201)
def create_email_submission(payload: EmailDraftCreate):
    created = create_email(payload.model_dump())
    return {"status": "created", "email": created}

@router.get("/api/emails/{email_id}")
def get_email_submission(email_id: str):
    item = get_email(email_id)
    if not item:
        raise HTTPException(status_code=404, detail="E-posta kaydi bulunamadi.")
    return {"email": item}

@router.patch("/api/emails/{email_id}")
def update_email_submission(email_id: str, payload: EmailDraftUpdate):
    state, item = update_email(email_id, payload.model_dump(exclude_unset=True))
    if state == "not_found":
        raise HTTPException(status_code=404, detail="E-posta kaydi bulunamadi.")
    if state == "locked":
        raise HTTPException(status_code=409, detail="Gonderilmis veya gonderilmekte olan e-posta duzenlenemez.")
    return {"status": "updated", "email": item}

@router.post("/api/emails/{email_id}/send")
def send_email_submission(email_id: str):
    status_code, body = send_approved_email(email_id)
    if status_code >= 400:
        raise HTTPException(status_code=status_code, detail=body)
    return body

@router.delete("/api/emails/{email_id}")
def delete_email_submission(email_id: str):
    state = delete_email(email_id)
    if state == "not_found":
        raise HTTPException(status_code=404, detail="E-posta kaydi bulunamadi.")
    if state == "locked":
        raise HTTPException(status_code=409, detail="Gonderilmis veya gonderilmekte olan e-posta silinemez.")
    return {"status": "deleted", "id": email_id}

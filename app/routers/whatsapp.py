from fastapi import APIRouter, Form, BackgroundTasks, HTTPException, Header
from fastapi.responses import PlainTextResponse
from typing import Optional
from ..services.extract import extract_from_text, extract_from_pdf, extract_from_docx
from ..services.google_sheets import append_row
from ..services.google_drive import upload_file_to_drive
from ..services.twilio_client import send_whatsapp_message, validate_twilio_signature

router = APIRouter()

@router.post("/twilio", response_class=PlainTextResponse)
async def receive_whatsapp(
    background_tasks: BackgroundTasks,
    SmsSid: str = Form(...),
    From: str = Form(...),
    Body: str = Form(""),
    NumMedia: int = Form(0),
    MediaUrl0: Optional[str] = Form(None),
    MediaContentType0: Optional[str] = Form(None),
    x_twilio_signature: Optional[str] = Header(None, alias="X-Twilio-Signature"),
):
    # Optional: Validate Twilio signature if reverse proxy provides header
    if x_twilio_signature is not None and not validate_twilio_signature(x_twilio_signature):
        raise HTTPException(status_code=403, detail="Invalid signature")

    extracted = None
    attachment_saved_drive_file_id = None

    if NumMedia and NumMedia > 0 and MediaUrl0:
        supported_types = {
            "application/pdf",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "application/msword",
        }
        if MediaContentType0 and MediaContentType0.lower() in supported_types:
            # Download the file and process
            extracted = await extract_from_media_url(MediaUrl0, MediaContentType0)
            # Save to drive in background
            background_tasks.add_task(upload_file_to_drive, MediaUrl0, MediaContentType0)
        else:
            # Unsupported media, fall back to body
            extracted = extract_from_text(Body)
    else:
        extracted = extract_from_text(Body)

    if not extracted:
        extracted = {"name": None, "email": None, "phone": None, "skills": None}

    # Store into Google Sheets
    background_tasks.add_task(append_row, [extracted.get("name"), extracted.get("email"), extracted.get("phone"), extracted.get("skills"), From, SmsSid])

    # Send confirmation
    background_tasks.add_task(send_whatsapp_message, to=From, body="Thanks! We've received your details and saved your resume.")

    return PlainTextResponse("OK")

async def extract_from_media_url(url: str, content_type: str):
    import requests
    from ..config import settings
    auth = None
    if settings.twilio_account_sid and settings.twilio_auth_token:
        auth = (settings.twilio_account_sid, settings.twilio_auth_token)
    response = requests.get(url, timeout=30, auth=auth)
    response.raise_for_status()
    data = response.content
    if content_type.lower() == "application/pdf":
        return extract_from_pdf(data)
    if content_type.lower() == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        return extract_from_docx(data)
    return None

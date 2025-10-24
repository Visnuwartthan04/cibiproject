from fastapi import FastAPI
from .routers import whatsapp

app = FastAPI(title="WhatsApp Resume Processor")

app.include_router(whatsapp.router, prefix="/webhooks/whatsapp", tags=["whatsapp"])
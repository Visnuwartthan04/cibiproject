import os
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseModel):
    twilio_account_sid: str | None = os.getenv("TWILIO_ACCOUNT_SID")
    twilio_auth_token: str | None = os.getenv("TWILIO_AUTH_TOKEN")
    twilio_whatsapp_number: str | None = os.getenv("TWILIO_WHATSAPP_NUMBER")

    google_service_account_json: str | None = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")
    google_sheets_spreadsheet_id: str | None = os.getenv("GOOGLE_SHEETS_SPREADSHEET_ID")
    google_drive_folder_id: str | None = os.getenv("GOOGLE_DRIVE_FOLDER_ID")

    environment: str = os.getenv("ENV", "development")

settings = Settings()

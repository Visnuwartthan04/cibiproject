# WhatsApp Resume Processor (FastAPI)

Demo system to receive WhatsApp messages via Twilio, extract resume fields, store in Google Sheets, upload original file to Google Drive, and auto-reply on WhatsApp.

## Prerequisites
- Python 3.10+
- A Twilio account with a WhatsApp sandbox or approved sender
- Google Cloud Service Account with Drive and Sheets API enabled

## Setup
1. Create and activate a virtualenv.
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and fill values.
4. Place your Google service account JSON at the path in `GOOGLE_SERVICE_ACCOUNT_JSON`.
5. Create a Google Sheet and share with the service account email. Put its ID in `GOOGLE_SHEETS_SPREADSHEET_ID`.
6. (Optional) Create a Drive folder and share with the service account. Put its ID in `GOOGLE_DRIVE_FOLDER_ID`.

## Run locally
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Expose your local server with a tunnel and configure Twilio WhatsApp Sandbox webhook to:
```
POST https://<your-public-url>/webhooks/whatsapp/twilio
```

## Twilio Webhook parameters used
We receive: `From`, `Body`, `NumMedia`, `MediaUrl0`, `MediaContentType0`.

## Behavior
- If PDF or DOCX is attached, we download and parse it.
- Extracted: name, email, phone, skills.
- Append a row to Google Sheets with extracted fields, sender, and `SmsSid`.
- Upload original resume to Google Drive.
- Send confirmation WhatsApp message back to the sender.

## Notes
- Signature validation is stubbed for demo purposes.
- Skills extraction uses a simple keyword list.

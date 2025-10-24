import os
import io
import requests
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload
from google.oauth2.service_account import Credentials
from ..config import settings

SCOPES = [
    "https://www.googleapis.com/auth/drive.file",
]

_service = None


def _get_service():
    global _service
    if _service is not None:
        return _service
    if not settings.google_service_account_json:
        raise RuntimeError("GOOGLE_SERVICE_ACCOUNT_JSON not configured")
    creds = Credentials.from_service_account_file(settings.google_service_account_json, scopes=SCOPES)
    _service = build('drive', 'v3', credentials=creds)
    return _service


def upload_file_to_drive(media_url: str, content_type: str):
    service = _get_service()
    resp = requests.get(media_url, timeout=30)
    resp.raise_for_status()
    content = resp.content

    file_metadata = {
        'name': 'resume',
        'mimeType': content_type,
    }
    if settings.google_drive_folder_id:
        file_metadata['parents'] = [settings.google_drive_folder_id]

    media = MediaIoBaseUpload(io.BytesIO(content), mimetype=content_type, chunksize=1024 * 1024, resumable=False)
    created = service.files().create(body=file_metadata, media_body=media, fields='id, name').execute()
    return created.get('id')

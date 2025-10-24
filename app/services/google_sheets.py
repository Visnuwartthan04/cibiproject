from typing import List
import gspread
from google.oauth2.service_account import Credentials
from ..config import settings

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file",
]

_cached_client = None


def _get_client():
    global _cached_client
    if _cached_client is not None:
        return _cached_client
    if not settings.google_service_account_json:
        raise RuntimeError("GOOGLE_SERVICE_ACCOUNT_JSON not configured")
    creds = Credentials.from_service_account_file(settings.google_service_account_json, scopes=SCOPES)
    _cached_client = gspread.authorize(creds)
    return _cached_client


def append_row(row: List[str]):
    gc = _get_client()
    if not settings.google_sheets_spreadsheet_id:
        raise RuntimeError("GOOGLE_SHEETS_SPREADSHEET_ID not configured")
    sh = gc.open_by_key(settings.google_sheets_spreadsheet_id)
    ws = sh.sheet1
    ws.append_row(row, value_input_option="USER_ENTERED")

import hmac
import hashlib
import base64
from typing import Optional
from twilio.rest import Client
from ..config import settings

_twilio_client: Optional[Client] = None


def get_client() -> Client:
    global _twilio_client
    if _twilio_client is None:
        if not settings.twilio_account_sid or not settings.twilio_auth_token:
            raise RuntimeError("Twilio credentials not configured")
        _twilio_client = Client(settings.twilio_account_sid, settings.twilio_auth_token)
    return _twilio_client


def _normalize_whatsapp_from(number: str) -> str:
    if number.startswith("whatsapp:"):
        return number
    return f"whatsapp:{number}"


def send_whatsapp_message(to: str, body: str):
    client = get_client()
    if not settings.twilio_whatsapp_number:
        raise RuntimeError("TWILIO_WHATSAPP_NUMBER not configured")
    from_number = _normalize_whatsapp_from(settings.twilio_whatsapp_number)
    client.messages.create(
        from_=from_number,
        to=to,
        body=body,
    )


# Basic stub: In production, compute HMAC with URL and params using Twilio's algorithm.
# Here we just allow bypass unless a proxy verifies it and forwards a header to check.

def validate_twilio_signature(sig: str) -> bool:
    # This is a placeholder; real validation should reconstruct signed payload.
    return True

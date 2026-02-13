from twilio.rest import Client

from smart_hub.config.settings import (
    TWILIO_ACCOUNT_SID,
    TWILIO_AUTH_TOKEN,
    TWILIO_WHATSAPP_NUMBER,
)

_client = None


def _get_client() -> Client:
    global _client
    if _client is None:
        _client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    return _client


def send_whatsapp_message(to: str, body: str) -> str:
    """Send a WhatsApp message. `to` should be like 'whatsapp:+972...'"""
    client = _get_client()
    # WhatsApp has a 1600 char limit
    if len(body) > 1600:
        body = body[:1597] + "..."
    message = client.messages.create(
        from_=TWILIO_WHATSAPP_NUMBER,
        body=body,
        to=to,
    )
    return message.sid

"""Flask app for Kibbutz Smart Hub WhatsApp webhook."""
import sys
import io
import threading

# Fix Windows console encoding for Hebrew
if sys.stdout and hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse

from smart_hub.whatsapp.handler import handle_incoming_message

app = Flask(__name__)


def _process_message_async(from_number: str, incoming_msg: str):
    """Process the message in a background thread and send reply via Twilio API."""
    try:
        handle_incoming_message(from_number, incoming_msg)
    except Exception as e:
        print(f"[Async] Error processing message: {e}", flush=True)
        from smart_hub.whatsapp.twilio_client import send_whatsapp_message
        try:
            send_whatsapp_message(
                from_number,
                "מצטער, לא הצלחתי לעבד את ההודעה. נסה שוב או פנה למזכירות הקיבוץ: 08-6551000"
            )
        except Exception:
            pass


@app.route("/webhook", methods=["POST"])
def whatsapp_webhook():
    """Twilio WhatsApp webhook endpoint.

    Returns an empty response immediately (within Twilio's 15s timeout),
    then processes the message asynchronously and sends the reply via the
    Twilio REST API.
    """
    incoming_msg = request.values.get("Body", "").strip()
    from_number = request.values.get("From", "")
    print(f"[Webhook] From={from_number} Body={incoming_msg}", flush=True)

    if not incoming_msg:
        resp = MessagingResponse()
        resp.message("קיבלתי הודעה ריקה. נסה שוב.")
        return str(resp)

    # Process in background thread — respond to Twilio immediately
    thread = threading.Thread(
        target=_process_message_async,
        args=(from_number, incoming_msg),
    )
    thread.start()

    # Return empty TwiML so Twilio doesn't time out
    return str(MessagingResponse())


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return {"status": "ok"}, 200


@app.route("/ingest", methods=["POST"])
def trigger_ingest():
    """Manual trigger to re-ingest documents from Google Drive."""
    from smart_hub.rag.pipeline import ingest_from_drive
    try:
        count = ingest_from_drive()
        return {"status": "ok", "chunks_ingested": count}, 200
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    print("=== Starting Smart Hub Server ===", flush=True)
    app.run(host="0.0.0.0", port=8080, debug=False)

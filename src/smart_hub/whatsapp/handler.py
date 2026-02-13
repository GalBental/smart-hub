from smart_hub.crew import KibbutzHub
from smart_hub.whatsapp.twilio_client import send_whatsapp_message
from smart_hub.tools.conversation_tools import add_to_history


def handle_incoming_message(from_number: str, message_body: str) -> str:
    """Process an incoming WhatsApp message through the CrewAI pipeline."""
    # Store user message in history
    add_to_history(from_number, "user", message_body)

    try:
        hub = KibbutzHub()
        response_text = hub.route_and_answer(message_body)
    except Exception as e:
        print(f"[Handler] Error processing message: {e}")
        response_text = (
            "מצטער, לא הצלחתי לעבד את ההודעה כרגע. "
            "נסה שוב או פנה למזכירות הקיבוץ: 08-6551000"
        )

    # Store assistant response in history
    add_to_history(from_number, "assistant", response_text)

    # Send via WhatsApp
    try:
        send_whatsapp_message(from_number, response_text)
    except Exception as e:
        print(f"[Handler] Error sending WhatsApp message: {e}")

    return response_text

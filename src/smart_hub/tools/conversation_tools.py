import time
from typing import Type, Dict, List

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


# Simple in-memory conversation store keyed by phone number
_conversations: Dict[str, List[Dict]] = {}
MAX_HISTORY = 10


class GetHistoryInput(BaseModel):
    phone_number: str = Field(..., description="The user's WhatsApp phone number.")


class ConversationHistoryTool(BaseTool):
    name: str = "get_conversation_history"
    description: str = "Retrieve the recent conversation history for a WhatsApp user."
    args_schema: Type[BaseModel] = GetHistoryInput

    def _run(self, phone_number: str) -> str:
        history = _conversations.get(phone_number, [])
        if not history:
            return "No previous conversation history for this user."
        lines = []
        for msg in history[-MAX_HISTORY:]:
            role = msg.get("role", "user")
            text = msg.get("text", "")
            lines.append(f"[{role}]: {text}")
        return "\n".join(lines)


def add_to_history(phone_number: str, role: str, text: str):
    """Utility function called by the WhatsApp handler to store messages."""
    if phone_number not in _conversations:
        _conversations[phone_number] = []
    _conversations[phone_number].append({
        "role": role,
        "text": text,
        "timestamp": time.time(),
    })
    # Trim old messages
    if len(_conversations[phone_number]) > MAX_HISTORY * 2:
        _conversations[phone_number] = _conversations[phone_number][-MAX_HISTORY:]

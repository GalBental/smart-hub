"""
KibbutzHub – keyword routing + direct RAG (no LLM formatting).

The small local LLM (llama3.2:3b) struggles with Hebrew, so we:
1. Route by Hebrew keywords (fast, accurate).
2. Search the vector store directly.
3. Return the best-matching document text as-is — no LLM rephrasing.
"""

from smart_hub.rag.vectorstore import VectorStore

_NO_ANSWER = "לא מצאתי מידע על כך במסמכי הקהילה. אנא פנה/י למזכירות הקיבוץ: 08-6551000"

# Source file → friendly Hebrew label
_SOURCE_LABELS = {
    "directory.txt": "ספר טלפונים ומידע כללי",
    "insurance_info.txt": "מידע ביטוחי",
    "kibbutz_regulations.txt": "תקנון הקיבוץ",
}

# Route → which source files are preferred
_ROUTE_SOURCES = {
    "insurance": {"insurance_info.txt"},
    "directory": {"directory.txt"},
    "regulations": {"kibbutz_regulations.txt"},
}


class KibbutzHub:
    """Kibbutz Mashabi Sade Smart Community Hub."""

    # ── Keyword lists ──────────────────────────────────────

    _GREETINGS = {"שלום", "היי", "הי", "בוקר טוב", "ערב טוב", "מה נשמע", "אהלן", "hello", "hi"}

    _INSURANCE_KEYWORDS = [
        "ביטוח", "סיעוד", "סיעודי", "מעמד חברתי", "עצמאי", "גמלאי",
        "פנסיה", "כללית", "פלטינום", "ביטוח בריאות", "ביטוח רפואי",
        "זכויות ביטוח", "זכויות של חבר",
    ]
    _DIRECTORY_KEYWORDS = [
        "טלפון", "מספר", "שעות", "בריכה", "מכולת", "חדר אוכל", "מרפאה",
        "גנן", "אחזקה", "מזכירות", "פתיחה", "סגירה", "כביסה", "מציל",
        "ארוחה", "ארוחת", "תחזוקה",
    ]
    _REGULATIONS_KEYWORDS = [
        "תקנון", "חוק", "בנייה", "חניה", "חיות", "כלב", "חתול",
        "מרפסת", "שיפוץ", "זכויות בנייה", "הרחבה", "ועדה", "סעיף",
    ]

    # ── Routing ────────────────────────────────────────────

    def _route(self, message: str) -> str:
        """Return route: greeting / insurance / directory / regulations / unknown."""
        msg = message.strip()
        # Greetings
        for g in self._GREETINGS:
            if msg == g or msg == g + "!" or msg == g + "?":
                return "greeting"
        # Keyword matching
        for kw in self._INSURANCE_KEYWORDS:
            if kw in msg:
                return "insurance"
        for kw in self._DIRECTORY_KEYWORDS:
            if kw in msg:
                return "directory"
        for kw in self._REGULATIONS_KEYWORDS:
            if kw in msg:
                return "regulations"
        return "unknown"

    # ── Main entry point ───────────────────────────────────

    def route_and_answer(self, user_message: str) -> str:
        route = self._route(user_message)
        print(f"[Router] route={route} msg={user_message}", flush=True)

        if route == "greeting":
            return (
                "שלום! 👋 אני העוזר הדיגיטלי של קיבוץ משאבי שדה.\n"
                "אפשר לשאול אותי על:\n"
                "• תקנון וחוקי הקיבוץ\n"
                "• ביטוח ומעמד חברתי\n"
                "• טלפונים ושעות פתיחה\n"
                "במה אוכל לעזור?"
            )

        if route == "unknown":
            return (
                "לא הצלחתי להבין את השאלה. אפשר לנסח מחדש?\n"
                "אפשר לשאול אותי על:\n"
                "• תקנון וחוקי הקיבוץ\n"
                "• ביטוח ומעמד חברתי\n"
                "• טלפונים ושעות פתיחה\n"
                "או לפנות למזכירות: 08-6551000"
            )

        # RAG search
        store = VectorStore()
        results = store.search(user_message, top_k=5)

        if not results:
            return _NO_ANSWER

        # Prefer results from the route's expected source
        preferred_sources = _ROUTE_SOURCES.get(route, set())
        preferred = [r for r in results if r["metadata"].get("source") in preferred_sources]
        fallback = [r for r in results if r["metadata"].get("source") not in preferred_sources]

        # Use preferred results first, then fallback
        ordered = preferred + fallback

        # Take the best matching result (highest score from preferred source)
        best = ordered[0]
        source = best["metadata"].get("source", "")
        source_label = _SOURCE_LABELS.get(source, source)
        text = best["text"].strip()

        # Build response
        response = f"📋 *{source_label}*\n\n{text}"

        # Trim to WhatsApp limit
        if len(response) > 1550:
            response = response[:1550] + "..."

        response += f"\n\n📞 לשאלות נוספות: מזכירות 08-6551000"
        return response

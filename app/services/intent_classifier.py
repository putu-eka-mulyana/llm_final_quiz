from app.prompts.intent_prompt import INTENT_SYSTEM_PROMPT


ALLOWED_INTENTS = {
    "info_obat",
    "jadwal_dokter",
    "info_klinik",
    "pendaftaran_pasien",
    "out_of_scope_medical",
    "fallback",
}


class IntentClassifier:
    def __init__(self, model):
        schema = {
            "title": "IntentClassification",
            "type": "object",
            "properties": {
                "intent": {"type": "string"},
                "search_term": {"type": "string"},
                "phone_number": {"type": "string"},
                "complaint": {"type": "string"},
            },
            "required": ["intent"],
        }
        self.model = model.with_structured_output(schema)

    @staticmethod
    def _clean_optional(value) -> str:
        if value is None:
            return ""
        return str(value).strip()

    def classify(self, user_message: str, chat_history: list[dict]) -> dict:
        payload = self.model.invoke([
            ("system", INTENT_SYSTEM_PROMPT),
            ("human", f"history={chat_history}\nmessage={user_message}"),
        ])
        if not isinstance(payload, dict):
            payload = {}
        intent = payload.get("intent", "fallback")
        if not isinstance(intent, str) or intent not in ALLOWED_INTENTS:
            intent = "fallback"
        return {
            "intent": intent,
            "entities": {
                "search_term": self._clean_optional(payload.get("search_term")),
                "phone_number": self._clean_optional(payload.get("phone_number")),
                "complaint": self._clean_optional(payload.get("complaint")),
            },
        }

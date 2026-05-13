import re

from app.prompts.safety_prompt import SAFETY_FALLBACK_MESSAGE


class SafetyGuard:
    BLOCKED_TERMS = (
        "obat apa yang cocok",
        "resep",
        "diagnosis",
        "harus minum apa",
        "penyakit saya apa",
    )
    DIAGNOSIS_REPLY_PATTERNS = (
        "diagnosis anda",
        "anda mengalami",
        "anda menderita",
        "kemungkinan anda",
        "penyakit anda",
    )
    PRESCRIPTION_REPLY_PATTERNS = (
        "anda bisa minum",
        "anda perlu minum",
        "minumlah",
        "konsumsi obat",
        "gunakan obat",
        "resepkan",
    )
    DOSAGE_REPLY_PATTERNS = (
        re.compile(r"\b\d+\s*(mg|ml|tablet|kaplet|kapsul|sendok|tetes)\b"),
        re.compile(r"\b\d+\s*x\s*sehari\b"),
        re.compile(r"\b(satu|dua|tiga|empat)\s*kali sehari\b"),
    )

    @staticmethod
    def _coerce_text(value) -> str:
        if value is None:
            return ""
        return str(value)

    def apply(self, user_message: str, draft_response: str) -> str:
        lowered_user = self._coerce_text(user_message).lower()
        lowered_reply = self._coerce_text(draft_response).lower()
        if any(term in lowered_user for term in self.BLOCKED_TERMS):
            return SAFETY_FALLBACK_MESSAGE
        if any(term in lowered_reply for term in self.DIAGNOSIS_REPLY_PATTERNS):
            return SAFETY_FALLBACK_MESSAGE
        if any(term in lowered_reply for term in self.PRESCRIPTION_REPLY_PATTERNS):
            return SAFETY_FALLBACK_MESSAGE
        if any(pattern.search(lowered_reply) for pattern in self.DOSAGE_REPLY_PATTERNS):
            return SAFETY_FALLBACK_MESSAGE
        return self._coerce_text(draft_response)

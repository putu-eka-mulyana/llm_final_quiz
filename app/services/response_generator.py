import json

from app.prompts.response_prompt import RESPONSE_SYSTEM_PROMPT


class ResponseGenerator:
    IGNORED_CONTENT_TYPES = {"tool_use", "tool_result"}

    def __init__(self, model):
        self.model = model

    @classmethod
    def _normalize_data(cls, value):
        if value is None or isinstance(value, (bool, int, float, str)):
            return value
        if isinstance(value, bytes):
            return value.decode("utf-8", errors="replace")
        if isinstance(value, dict):
            return {
                str(key): cls._normalize_data(item)
                for key, item in value.items()
            }
        if isinstance(value, (list, tuple)):
            return [cls._normalize_data(item) for item in value]
        if isinstance(value, (set, frozenset)):
            normalized_items = [cls._normalize_data(item) for item in value]
            return sorted(
                normalized_items,
                key=lambda item: json.dumps(item, ensure_ascii=False, sort_keys=True),
            )
        return str(value)

    @classmethod
    def _normalize_content(cls, value) -> str:
        if value is None:
            return ""
        if isinstance(value, bytes):
            return value.decode("utf-8", errors="replace")
        if isinstance(value, str):
            return value
        if isinstance(value, (list, tuple)):
            parts = [cls._normalize_content(item).strip() for item in value]
            return "\n".join(part for part in parts if part)
        if isinstance(value, dict):
            if value.get("type") in cls.IGNORED_CONTENT_TYPES:
                return ""
            if "text" in value:
                text = cls._normalize_content(value.get("text")).strip()
                if text:
                    return text
            if "content" in value:
                content = cls._normalize_content(value.get("content")).strip()
                if content:
                    return content
            return json.dumps(cls._normalize_data(value), ensure_ascii=False, sort_keys=True)

        text = getattr(value, "text", None)
        if text is not None:
            return cls._normalize_content(text)

        nested_content = getattr(value, "content", None)
        if nested_content is not None and nested_content is not value:
            return cls._normalize_content(nested_content)

        return str(value)

    def generate(self, *, user_message: str, intent: str, retrieved_data):
        human_message = json.dumps(
            {
                "intent": intent,
                "user_message": user_message,
                "data": self._normalize_data(retrieved_data),
            },
            ensure_ascii=False,
            sort_keys=True,
        )
        response = self.model.invoke([
            ("system", RESPONSE_SYSTEM_PROMPT),
            ("human", human_message),
        ])

        return self._normalize_content(getattr(response, "content", None)).strip()

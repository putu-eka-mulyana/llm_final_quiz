from typing import Any

from typing_extensions import TypedDict


class AgentState(TypedDict, total=False):
    session_id: str
    user_message: str
    chat_history: list[dict[str, Any]]
    intent: str
    entities: dict[str, str]
    retrieved_data: Any
    registration_phone_number: str
    registration_complaint: str
    missing_fields: list[str]
    final_response: str
    error: str

from app.repositories.registration_repository import RegistrationRepository
from app.utils.validators import is_valid_phone_number, normalize_phone_number


class RegistrationService:
    def __init__(self, repository: RegistrationRepository):
        self.repository = repository

    def prepare(self, phone_number: str, complaint: str) -> dict:
        missing_fields: list[str] = []
        normalized_phone = normalize_phone_number(phone_number)
        cleaned_complaint = complaint.strip() if isinstance(complaint, str) else ""

        if not is_valid_phone_number(normalized_phone):
            missing_fields.append("phone_number")
        if not cleaned_complaint:
            missing_fields.append("complaint")

        return {
            "phone_number": normalized_phone,
            "complaint": cleaned_complaint,
            "missing_fields": missing_fields,
        }

    def save(self, phone_number: str, complaint: str) -> dict:
        prepared = self.prepare(phone_number=phone_number, complaint=complaint)
        if prepared["missing_fields"]:
            raise ValueError("Registration data is incomplete")
        return self.repository.create(
            phone_number=prepared["phone_number"],
            complaint=prepared["complaint"],
        )

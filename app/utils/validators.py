import re
from typing import Any



def normalize_phone_number(value: Any) -> str:
    if not value:
        return ""

    digits = re.sub(r"\D", "", str(value))
    if digits.startswith("62"):
        digits = "0" + digits[2:]
    return digits



def is_valid_phone_number(value: Any) -> bool:
    digits = normalize_phone_number(value)
    return digits.startswith("0") and 10 <= len(digits) <= 15

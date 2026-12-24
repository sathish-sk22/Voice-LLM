import re

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def is_valid_email(email: str) -> bool:
    """Return True if email looks like a valid address."""
    return bool(email and EMAIL_REGEX.match(email.strip()))


def validate_required_fields(data: dict, fields: list[str]) -> list[str]:
    """Return a list of missing or blank required field names."""
    missing = []
    for field in fields:
        value = data.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            missing.append(field)
    return missing

import re

SENSITIVE_FIELDS = frozenset(
    {
        "card_number",
        "cvv",
        "password",
        "secret",
        "token",
        "api_key",
        "ssn",
        "social_security",
    }
)


def mask_card_number(card_number):
    if not card_number or not isinstance(card_number, str):
        return ""
    cleaned = re.sub(r"[\s\-]", "", card_number)
    if len(cleaned) < 4:
        return "****"
    return "*" * (len(cleaned) - 4) + cleaned[-4:]


def redact_sensitive_fields(data, sensitive_keys=None):
    if sensitive_keys is None:
        sensitive_keys = SENSITIVE_FIELDS

    if not isinstance(data, dict):
        return data

    redacted = {}
    for key, value in data.items():
        if key.lower() in sensitive_keys:
            redacted[key] = "[REDACTED]"
        elif isinstance(value, dict):
            redacted[key] = redact_sensitive_fields(value, sensitive_keys)
        elif isinstance(value, list):
            redacted[key] = [
                redact_sensitive_fields(item, sensitive_keys)
                if isinstance(item, dict)
                else item
                for item in value
            ]
        else:
            redacted[key] = value
    return redacted

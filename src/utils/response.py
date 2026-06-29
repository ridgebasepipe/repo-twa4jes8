import json
import os
from datetime import datetime, timezone

_EXPOSE_INTERNAL_ERRORS = os.environ.get("EXPOSE_INTERNAL_ERRORS", "").lower() in (
    "1",
    "true",
)

_SAFE_ERROR_CODES = frozenset(
    {
        "VALIDATION_ERROR",
        "NOT_FOUND",
        "UNAUTHORIZED",
        "FORBIDDEN",
    }
)


def format_api_response(data, status="success", message=None):
    response = {
        "status": status,
        "data": data,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    if message:
        response["message"] = message
    return json.dumps(response)


def format_error_response(error_message, error_code=None, status="error"):
    if error_code in _SAFE_ERROR_CODES or _EXPOSE_INTERNAL_ERRORS:
        safe_message = error_message
    else:
        safe_message = "An internal error occurred"

    response = {
        "status": status,
        "error": {
            "message": safe_message,
        },
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    if error_code:
        response["error"]["code"] = error_code
    return json.dumps(response)

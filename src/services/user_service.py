import json
from datetime import datetime, timezone

from src.utils.logging_config import get_logger
from src.utils.pagination import paginate_results
from src.utils.response import format_api_response, format_error_response
from src.utils.sanitization import sanitize_string
from src.utils.validation import validate_email, validate_phone

logger = get_logger(__name__)


def get_user(user_id):
    logger.info("Fetching user with id: %s", user_id)
    try:
        user = {"id": user_id, "name": "Test User", "email": "test@example.com"}
        return format_api_response(user)
    except Exception as e:
        logger.error("Error fetching user: %s", str(e))
        return format_error_response(str(e), error_code="USER_FETCH_ERROR")


def create_user(data):
    logger.info("Creating user with data: %s", json.dumps(data))

    name = sanitize_string(data.get("name", ""))
    email = data.get("email", "")
    phone = data.get("phone", "")

    if not name:
        return format_error_response("Name is required", error_code="VALIDATION_ERROR")
    if not validate_email(email):
        return format_error_response(
            "Invalid email address", error_code="VALIDATION_ERROR"
        )
    if phone and not validate_phone(phone):
        return format_error_response(
            "Invalid phone number", error_code="VALIDATION_ERROR"
        )

    user = {
        "id": "new-user-id",
        "name": name,
        "email": email,
        "phone": phone,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    return format_api_response(user, message="User created successfully")


def list_users(page=1, per_page=20):
    logger.info("Listing users - page: %d, per_page: %d", page, per_page)
    try:
        users = [
            {"id": f"user-{i}", "name": f"User {i}", "email": f"user{i}@example.com"}
            for i in range(50)
        ]
        result = paginate_results(users, page, per_page)
        return format_api_response(result)
    except Exception as e:
        logger.error("Error listing users: %s", str(e))
        return format_error_response(str(e), error_code="USER_LIST_ERROR")

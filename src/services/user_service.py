import logging
import re
import json
from datetime import datetime, timezone


logger = logging.getLogger(__name__)
handler = logging.StreamHandler()
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(logging.INFO)


def validate_email(email):
    if not email or not isinstance(email, str):
        return False
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def validate_phone(phone):
    if not phone or not isinstance(phone, str):
        return False
    cleaned = re.sub(r"[\s\-\(\)]", "", phone)
    pattern = r"^\+?[0-9]{10,15}$"
    return bool(re.match(pattern, cleaned))


def sanitize_string(value):
    if not isinstance(value, str):
        return ""
    value = value.strip()
    value = re.sub(r"<[^>]*>", "", value)
    value = re.sub(r"\s+", " ", value)
    return value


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
    response = {
        "status": status,
        "error": {
            "message": error_message,
        },
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    if error_code:
        response["error"]["code"] = error_code
    return json.dumps(response)


def paginate_results(items, page=1, per_page=20):
    if page < 1:
        page = 1
    if per_page < 1:
        per_page = 20
    if per_page > 100:
        per_page = 100
    total = len(items)
    start = (page - 1) * per_page
    end = start + per_page
    paginated_items = items[start:end]
    return {
        "items": paginated_items,
        "page": page,
        "per_page": per_page,
        "total": total,
        "total_pages": (total + per_page - 1) // per_page,
    }


def retry_operation(func, max_retries=3, delay=1.0):
    import time

    last_exception = None
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            last_exception = e
            logger.warning(
                "Attempt %d/%d failed: %s", attempt + 1, max_retries, str(e)
            )
            if attempt < max_retries - 1:
                time.sleep(delay * (2**attempt))
    raise last_exception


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

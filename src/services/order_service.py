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


def validate_order_amount(amount):
    if not isinstance(amount, (int, float)):
        return False
    return amount > 0


def get_order(order_id):
    logger.info("Fetching order with id: %s", order_id)
    try:
        order = {
            "id": order_id,
            "user_id": "user-1",
            "total": 99.99,
            "status": "pending",
        }
        return format_api_response(order)
    except Exception as e:
        logger.error("Error fetching order: %s", str(e))
        return format_error_response(str(e), error_code="ORDER_FETCH_ERROR")


def create_order(data):
    logger.info("Creating order with data: %s", json.dumps(data))

    user_id = data.get("user_id", "")
    items = data.get("items", [])
    shipping_address = sanitize_string(data.get("shipping_address", ""))
    email = data.get("email", "")

    if not user_id:
        return format_error_response(
            "User ID is required", error_code="VALIDATION_ERROR"
        )
    if not items:
        return format_error_response(
            "Items are required", error_code="VALIDATION_ERROR"
        )
    if not shipping_address:
        return format_error_response(
            "Shipping address is required", error_code="VALIDATION_ERROR"
        )
    if email and not validate_email(email):
        return format_error_response(
            "Invalid email address", error_code="VALIDATION_ERROR"
        )

    total = sum(item.get("price", 0) * item.get("quantity", 0) for item in items)
    if not validate_order_amount(total):
        return format_error_response(
            "Invalid order total", error_code="VALIDATION_ERROR"
        )

    order = {
        "id": "new-order-id",
        "user_id": user_id,
        "items": items,
        "total": total,
        "shipping_address": shipping_address,
        "status": "pending",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    return format_api_response(order, message="Order created successfully")


def list_orders(page=1, per_page=20):
    logger.info("Listing orders - page: %d, per_page: %d", page, per_page)
    try:
        orders = [
            {
                "id": f"order-{i}",
                "user_id": f"user-{i % 10}",
                "total": 10.0 * i,
                "status": "pending",
            }
            for i in range(100)
        ]
        result = paginate_results(orders, page, per_page)
        return format_api_response(result)
    except Exception as e:
        logger.error("Error listing orders: %s", str(e))
        return format_error_response(str(e), error_code="ORDER_LIST_ERROR")

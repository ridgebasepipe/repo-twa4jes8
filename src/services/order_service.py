import json
from datetime import datetime, timezone

from src.utils.logging_config import get_logger
from src.utils.pagination import paginate_results
from src.utils.response import format_api_response, format_error_response
from src.utils.sanitization import sanitize_string
from src.utils.validation import validate_email

logger = get_logger(__name__)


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

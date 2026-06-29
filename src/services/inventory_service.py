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


def generate_slug(name):
    slug = name.lower().strip()
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)
    slug = re.sub(r"[\s]+", "-", slug)
    slug = re.sub(r"-+", "-", slug)
    return slug.strip("-")


def get_inventory(product_id):
    logger.info("Fetching inventory for product: %s", product_id)
    try:
        inventory = {
            "product_id": product_id,
            "quantity": 100,
            "warehouse": "main",
            "last_updated": datetime.now(timezone.utc).isoformat(),
        }
        return format_api_response(inventory)
    except Exception as e:
        logger.error("Error fetching inventory: %s", str(e))
        return format_error_response(str(e), error_code="INVENTORY_FETCH_ERROR")


def update_inventory(product_id, quantity_change, reason=""):
    logger.info(
        "Updating inventory for product: %s, change: %d", product_id, quantity_change
    )

    if not product_id:
        return format_error_response(
            "Product ID is required", error_code="VALIDATION_ERROR"
        )
    if not isinstance(quantity_change, int):
        return format_error_response(
            "Quantity change must be an integer", error_code="VALIDATION_ERROR"
        )

    reason = sanitize_string(reason)

    inventory = {
        "product_id": product_id,
        "quantity_change": quantity_change,
        "reason": reason,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    return format_api_response(inventory, message="Inventory updated successfully")


def list_inventory(page=1, per_page=20):
    logger.info("Listing inventory - page: %d, per_page: %d", page, per_page)
    try:
        items = [
            {
                "product_id": f"product-{i}",
                "product_slug": generate_slug(f"Product {i}"),
                "quantity": 50 + i,
                "warehouse": "main",
            }
            for i in range(40)
        ]
        result = paginate_results(items, page, per_page)
        return format_api_response(result)
    except Exception as e:
        logger.error("Error listing inventory: %s", str(e))
        return format_error_response(str(e), error_code="INVENTORY_LIST_ERROR")


def low_stock_alert(threshold=10):
    logger.info("Checking low stock items with threshold: %d", threshold)
    try:
        all_items = [
            {
                "product_id": f"product-{i}",
                "quantity": i % 20,
                "warehouse": "main",
            }
            for i in range(40)
        ]
        low_stock = [item for item in all_items if item["quantity"] < threshold]
        return format_api_response(
            {"items": low_stock, "count": len(low_stock)},
            message=f"Found {len(low_stock)} low stock items",
        )
    except Exception as e:
        logger.error("Error checking low stock: %s", str(e))
        return format_error_response(str(e), error_code="LOW_STOCK_ERROR")

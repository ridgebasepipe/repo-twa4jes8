from datetime import datetime, timezone

from src.utils.logging_config import get_logger
from src.utils.pagination import paginate_results
from src.utils.response import format_api_response, format_error_response
from src.utils.sanitization import generate_slug, sanitize_string

logger = get_logger(__name__)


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

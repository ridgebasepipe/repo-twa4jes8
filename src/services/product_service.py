import json
from datetime import datetime, timezone

from src.utils.logging_config import get_logger
from src.utils.pagination import paginate_results
from src.utils.response import format_api_response, format_error_response
from src.utils.sanitization import generate_slug, sanitize_string

logger = get_logger(__name__)


def validate_price(price):
    if not isinstance(price, (int, float)):
        return False
    return price >= 0


def get_product(product_id):
    logger.info("Fetching product with id: %s", product_id)
    try:
        product = {
            "id": product_id,
            "name": "Test Product",
            "price": 29.99,
            "slug": "test-product",
        }
        return format_api_response(product)
    except Exception as e:
        logger.error("Error fetching product: %s", str(e))
        return format_error_response(str(e), error_code="PRODUCT_FETCH_ERROR")


def create_product(data):
    logger.info("Creating product with data: %s", json.dumps(data))

    name = sanitize_string(data.get("name", ""))
    description = sanitize_string(data.get("description", ""))
    price = data.get("price", 0)

    if not name:
        return format_error_response("Name is required", error_code="VALIDATION_ERROR")
    if not validate_price(price):
        return format_error_response(
            "Invalid price", error_code="VALIDATION_ERROR"
        )

    product = {
        "id": "new-product-id",
        "name": name,
        "description": description,
        "price": price,
        "slug": generate_slug(name),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    return format_api_response(product, message="Product created successfully")


def list_products(page=1, per_page=20):
    logger.info("Listing products - page: %d, per_page: %d", page, per_page)
    try:
        products = [
            {
                "id": f"product-{i}",
                "name": f"Product {i}",
                "price": 9.99 + i,
                "slug": f"product-{i}",
            }
            for i in range(75)
        ]
        result = paginate_results(products, page, per_page)
        return format_api_response(result)
    except Exception as e:
        logger.error("Error listing products: %s", str(e))
        return format_error_response(str(e), error_code="PRODUCT_LIST_ERROR")


def search_products(query, page=1, per_page=20):
    logger.info("Searching products with query: %s", query)
    try:
        query = sanitize_string(query)
        all_products = [
            {
                "id": f"product-{i}",
                "name": f"Product {i}",
                "price": 9.99 + i,
                "slug": f"product-{i}",
            }
            for i in range(75)
        ]
        filtered = [
            p for p in all_products if query.lower() in p["name"].lower()
        ]
        result = paginate_results(filtered, page, per_page)
        return format_api_response(result)
    except Exception as e:
        logger.error("Error searching products: %s", str(e))
        return format_error_response(str(e), error_code="PRODUCT_SEARCH_ERROR")

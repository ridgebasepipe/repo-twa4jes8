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


def validate_price(price):
    if not isinstance(price, (int, float)):
        return False
    return price >= 0


def generate_slug(name):
    slug = name.lower().strip()
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)
    slug = re.sub(r"[\s]+", "-", slug)
    slug = re.sub(r"-+", "-", slug)
    return slug.strip("-")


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

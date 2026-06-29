import json

from src.services.product_service import (
    create_product,
    get_product,
    list_products,
    search_products,
    validate_price,
)


class TestValidatePrice:
    def test_positive_int(self):
        assert validate_price(10) is True

    def test_positive_float(self):
        assert validate_price(9.99) is True

    def test_zero(self):
        assert validate_price(0) is True

    def test_negative(self):
        assert validate_price(-1) is False

    def test_string(self):
        assert validate_price("10") is False

    def test_none(self):
        assert validate_price(None) is False


class TestGetProduct:
    def test_returns_product(self):
        result = json.loads(get_product("product-1"))
        assert result["status"] == "success"
        assert result["data"]["id"] == "product-1"
        assert result["data"]["name"] == "Test Product"
        assert result["data"]["price"] == 29.99


class TestCreateProduct:
    def test_successful_creation(self):
        data = {"name": "Widget", "description": "A fine widget", "price": 19.99}
        result = json.loads(create_product(data))
        assert result["status"] == "success"
        assert result["data"]["name"] == "Widget"
        assert result["data"]["slug"] == "widget"
        assert result["message"] == "Product created successfully"

    def test_missing_name(self):
        data = {"description": "No name", "price": 10.0}
        result = json.loads(create_product(data))
        assert result["status"] == "error"
        assert result["error"]["code"] == "VALIDATION_ERROR"

    def test_invalid_price(self):
        data = {"name": "Widget", "price": -5}
        result = json.loads(create_product(data))
        assert result["status"] == "error"
        assert "Invalid price" in result["error"]["message"]

    def test_price_zero_is_valid(self):
        data = {"name": "Free Item", "price": 0}
        result = json.loads(create_product(data))
        assert result["status"] == "success"

    def test_xss_in_name_is_sanitized(self):
        data = {"name": "<script>alert('xss')</script>Widget", "price": 10.0}
        result = json.loads(create_product(data))
        assert result["status"] == "success"
        assert "<script>" not in result["data"]["name"]


class TestListProducts:
    def test_default_pagination(self):
        result = json.loads(list_products())
        assert result["status"] == "success"
        assert "items" in result["data"]
        assert "total" in result["data"]
        assert result["data"]["total"] == 75

    def test_custom_page(self):
        result = json.loads(list_products(page=2, per_page=10))
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 10


class TestSearchProducts:
    def test_search_with_match(self):
        result = json.loads(search_products("Product 1"))
        assert result["status"] == "success"
        assert result["data"]["total"] > 0

    def test_search_no_match(self):
        result = json.loads(search_products("nonexistent-xyz"))
        assert result["status"] == "success"
        assert result["data"]["total"] == 0

    def test_search_case_insensitive(self):
        result = json.loads(search_products("product"))
        assert result["status"] == "success"
        assert result["data"]["total"] == 75

    def test_search_with_pagination(self):
        result = json.loads(search_products("Product", page=1, per_page=5))
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 5

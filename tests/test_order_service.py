import json

from src.services.order_service import (
    create_order,
    get_order,
    list_orders,
    validate_order_amount,
)


class TestValidateOrderAmount:
    def test_positive_int(self):
        assert validate_order_amount(100) is True

    def test_positive_float(self):
        assert validate_order_amount(9.99) is True

    def test_zero(self):
        assert validate_order_amount(0) is False

    def test_negative(self):
        assert validate_order_amount(-10) is False

    def test_string(self):
        assert validate_order_amount("100") is False

    def test_none(self):
        assert validate_order_amount(None) is False


class TestGetOrder:
    def test_returns_order(self):
        result = json.loads(get_order("order-1"))
        assert result["status"] == "success"
        assert result["data"]["id"] == "order-1"
        assert result["data"]["status"] == "pending"


class TestCreateOrder:
    def _valid_data(self, **overrides):
        data = {
            "user_id": "user-1",
            "items": [{"price": 10.0, "quantity": 2}],
            "shipping_address": "123 Main St",
            "email": "test@example.com",
        }
        data.update(overrides)
        return data

    def test_successful_creation(self):
        result = json.loads(create_order(self._valid_data()))
        assert result["status"] == "success"
        assert result["data"]["total"] == 20.0
        assert result["data"]["status"] == "pending"
        assert result["message"] == "Order created successfully"

    def test_missing_user_id(self):
        result = json.loads(create_order(self._valid_data(user_id="")))
        assert result["status"] == "error"
        assert "User ID is required" in result["error"]["message"]

    def test_missing_items(self):
        result = json.loads(create_order(self._valid_data(items=[])))
        assert result["status"] == "error"
        assert "Items are required" in result["error"]["message"]

    def test_missing_shipping_address(self):
        result = json.loads(create_order(self._valid_data(shipping_address="")))
        assert result["status"] == "error"
        assert "Shipping address is required" in result["error"]["message"]

    def test_invalid_email(self):
        result = json.loads(create_order(self._valid_data(email="bad")))
        assert result["status"] == "error"
        assert "Invalid email" in result["error"]["message"]

    def test_no_email_skips_validation(self):
        result = json.loads(create_order(self._valid_data(email="")))
        assert result["status"] == "success"

    def test_zero_total_invalid(self):
        data = self._valid_data(items=[{"price": 0, "quantity": 0}])
        result = json.loads(create_order(data))
        assert result["status"] == "error"
        assert "Invalid order total" in result["error"]["message"]

    def test_multiple_items(self):
        data = self._valid_data(
            items=[
                {"price": 10.0, "quantity": 1},
                {"price": 5.0, "quantity": 3},
            ]
        )
        result = json.loads(create_order(data))
        assert result["status"] == "success"
        assert result["data"]["total"] == 25.0


class TestListOrders:
    def test_default_pagination(self):
        result = json.loads(list_orders())
        assert result["status"] == "success"
        assert "items" in result["data"]
        assert result["data"]["total"] == 100

    def test_custom_page(self):
        result = json.loads(list_orders(page=3, per_page=10))
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 10

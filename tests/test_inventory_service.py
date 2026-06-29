import json

import pytest

from src.services.inventory_service import (
    get_inventory,
    list_inventory,
    low_stock_alert,
    update_inventory,
)


class TestGetInventory:
    def test_returns_inventory(self):
        result = json.loads(get_inventory("product-1"))
        assert result["status"] == "success"
        assert result["data"]["product_id"] == "product-1"
        assert result["data"]["quantity"] == 100
        assert result["data"]["warehouse"] == "main"


class TestUpdateInventory:
    def test_successful_update(self):
        result = json.loads(update_inventory("product-1", 10, reason="Restock"))
        assert result["status"] == "success"
        assert result["data"]["product_id"] == "product-1"
        assert result["data"]["quantity_change"] == 10
        assert result["message"] == "Inventory updated successfully"

    def test_negative_quantity_change(self):
        result = json.loads(update_inventory("product-1", -5, reason="Sold"))
        assert result["status"] == "success"
        assert result["data"]["quantity_change"] == -5

    def test_missing_product_id(self):
        result = json.loads(update_inventory("", 10))
        assert result["status"] == "error"
        assert "Product ID is required" in result["error"]["message"]

    def test_non_integer_quantity(self):
        result = json.loads(update_inventory("product-1", 5.5))
        assert result["status"] == "error"
        assert "Quantity change must be an integer" in result["error"]["message"]

    def test_string_quantity(self):
        with pytest.raises(TypeError):
            update_inventory("product-1", "ten")

    def test_empty_reason(self):
        result = json.loads(update_inventory("product-1", 10))
        assert result["status"] == "success"


class TestListInventory:
    def test_default_pagination(self):
        result = json.loads(list_inventory())
        assert result["status"] == "success"
        assert "items" in result["data"]
        assert result["data"]["total"] == 40

    def test_custom_page(self):
        result = json.loads(list_inventory(page=2, per_page=10))
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 10


class TestLowStockAlert:
    def test_default_threshold(self):
        result = json.loads(low_stock_alert())
        assert result["status"] == "success"
        assert result["data"]["count"] > 0
        for item in result["data"]["items"]:
            assert item["quantity"] < 10

    def test_custom_threshold(self):
        result = json.loads(low_stock_alert(threshold=5))
        assert result["status"] == "success"
        for item in result["data"]["items"]:
            assert item["quantity"] < 5

    def test_high_threshold_captures_more(self):
        low = json.loads(low_stock_alert(threshold=5))
        high = json.loads(low_stock_alert(threshold=15))
        assert high["data"]["count"] >= low["data"]["count"]

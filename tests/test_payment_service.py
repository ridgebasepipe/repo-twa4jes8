import json

import pytest

from src.services.payment_service import (
    list_payments,
    process_payment,
    refund_payment,
    validate_card_number,
    validate_payment_amount,
)


class TestValidateCardNumber:
    def test_valid_visa(self):
        assert validate_card_number("4111111111111111") is True

    def test_valid_with_spaces(self):
        assert validate_card_number("4111 1111 1111 1111") is True

    def test_valid_with_dashes(self):
        assert validate_card_number("4111-1111-1111-1111") is True

    def test_invalid_luhn(self):
        assert validate_card_number("4111111111111112") is False

    def test_empty_string(self):
        assert validate_card_number("") is False

    def test_none(self):
        assert validate_card_number(None) is False

    def test_non_string(self):
        assert validate_card_number(12345) is False

    def test_non_digit(self):
        assert validate_card_number("abcdefghijklmnop") is False

    def test_too_short(self):
        assert validate_card_number("123") is False

    def test_too_long(self):
        assert validate_card_number("41111111111111111") is False

    def test_valid_amex_15_digit(self):
        assert validate_card_number("378282246310005") is True


class TestValidatePaymentAmount:
    def test_positive_int(self):
        assert validate_payment_amount(100) is True

    def test_positive_float(self):
        assert validate_payment_amount(9.99) is True

    def test_zero(self):
        assert validate_payment_amount(0) is False

    def test_negative(self):
        assert validate_payment_amount(-10) is False

    def test_string(self):
        assert validate_payment_amount("100") is False

    def test_none(self):
        assert validate_payment_amount(None) is False


class TestProcessPayment:
    def test_successful_payment(self):
        data = {
            "order_id": "order-1",
            "amount": 50.0,
            "card_number": "4111111111111111",
            "email": "test@example.com",
        }
        result = json.loads(process_payment(data))
        assert result["status"] == "success"
        assert result["data"]["order_id"] == "order-1"
        assert result["data"]["amount"] == 50.0
        assert result["data"]["status"] == "completed"
        assert result["message"] == "Payment processed successfully"

    def test_missing_order_id(self):
        data = {"amount": 50.0, "card_number": "4111111111111111"}
        result = json.loads(process_payment(data))
        assert result["status"] == "error"
        assert result["error"]["code"] == "VALIDATION_ERROR"

    def test_invalid_amount(self):
        data = {
            "order_id": "order-1",
            "amount": -10,
            "card_number": "4111111111111111",
        }
        result = json.loads(process_payment(data))
        assert result["status"] == "error"
        assert "Invalid payment amount" in result["error"]["message"]

    def test_invalid_card_number(self):
        data = {"order_id": "order-1", "amount": 50.0, "card_number": "1234"}
        result = json.loads(process_payment(data))
        assert result["status"] == "error"
        assert "Invalid card number" in result["error"]["message"]

    def test_invalid_email(self):
        data = {
            "order_id": "order-1",
            "amount": 50.0,
            "card_number": "4111111111111111",
            "email": "not-an-email",
        }
        result = json.loads(process_payment(data))
        assert result["status"] == "error"
        assert "Invalid email" in result["error"]["message"]

    def test_no_email_skips_validation(self):
        data = {
            "order_id": "order-1",
            "amount": 50.0,
            "card_number": "4111111111111111",
        }
        result = json.loads(process_payment(data))
        assert result["status"] == "success"


class TestRefundPayment:
    def test_successful_refund(self):
        result = json.loads(refund_payment("payment-1", reason="Customer request"))
        assert result["status"] == "success"
        assert result["data"]["payment_id"] == "payment-1"
        assert result["data"]["status"] == "refunded"
        assert result["message"] == "Payment refunded successfully"

    def test_refund_with_empty_reason(self):
        result = json.loads(refund_payment("payment-1"))
        assert result["status"] == "success"

    def test_missing_payment_id(self):
        result = json.loads(refund_payment(""))
        assert result["status"] == "error"
        assert result["error"]["code"] == "VALIDATION_ERROR"


class TestListPayments:
    def test_default_pagination(self):
        result = json.loads(list_payments())
        assert result["status"] == "success"
        assert "items" in result["data"]
        assert "total" in result["data"]

    def test_custom_page(self):
        result = json.loads(list_payments(page=2, per_page=10))
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 10

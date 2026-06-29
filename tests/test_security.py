from src.utils.security import mask_card_number, redact_sensitive_fields


class TestMaskCardNumber:
    def test_masks_full_card(self):
        assert mask_card_number("4111111111111111") == "************1111"

    def test_masks_card_with_spaces(self):
        assert mask_card_number("4111 1111 1111 1111") == "************1111"

    def test_masks_card_with_dashes(self):
        assert mask_card_number("4111-1111-1111-1111") == "************1111"

    def test_empty_returns_empty(self):
        assert mask_card_number("") == ""
        assert mask_card_number(None) == ""

    def test_short_input(self):
        assert mask_card_number("12") == "****"


class TestRedactSensitiveFields:
    def test_redacts_password(self):
        data = {"username": "john", "password": "secret123"}
        result = redact_sensitive_fields(data)
        assert result["username"] == "john"
        assert result["password"] == "[REDACTED]"

    def test_redacts_card_number(self):
        data = {"order_id": "123", "card_number": "4111111111111111"}
        result = redact_sensitive_fields(data)
        assert result["order_id"] == "123"
        assert result["card_number"] == "[REDACTED]"

    def test_redacts_nested(self):
        data = {"user": {"name": "john", "token": "abc123"}}
        result = redact_sensitive_fields(data)
        assert result["user"]["name"] == "john"
        assert result["user"]["token"] == "[REDACTED]"

    def test_redacts_list_of_dicts(self):
        data = {"users": [{"name": "john", "password": "secret"}, {"name": "jane"}]}
        result = redact_sensitive_fields(data)
        assert result["users"][0]["password"] == "[REDACTED]"
        assert result["users"][0]["name"] == "john"
        assert result["users"][1]["name"] == "jane"

    def test_list_with_non_dict_items(self):
        data = {"tags": ["a", "b", "c"]}
        result = redact_sensitive_fields(data)
        assert result["tags"] == ["a", "b", "c"]

    def test_non_dict_passthrough(self):
        assert redact_sensitive_fields("hello") == "hello"
        assert redact_sensitive_fields(123) == 123

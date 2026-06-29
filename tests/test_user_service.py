import json

from src.services.user_service import create_user, get_user, list_users


class TestGetUser:
    def test_returns_user(self):
        result = json.loads(get_user("user-1"))
        assert result["status"] == "success"
        assert result["data"]["id"] == "user-1"
        assert result["data"]["name"] == "Test User"
        assert result["data"]["email"] == "test@example.com"


class TestCreateUser:
    def test_successful_creation(self):
        data = {"name": "Alice", "email": "alice@example.com", "phone": "+1234567890"}
        result = json.loads(create_user(data))
        assert result["status"] == "success"
        assert result["data"]["name"] == "Alice"
        assert result["data"]["email"] == "alice@example.com"
        assert result["message"] == "User created successfully"

    def test_missing_name(self):
        data = {"email": "alice@example.com"}
        result = json.loads(create_user(data))
        assert result["status"] == "error"
        assert "Name is required" in result["error"]["message"]

    def test_invalid_email(self):
        data = {"name": "Alice", "email": "not-an-email"}
        result = json.loads(create_user(data))
        assert result["status"] == "error"
        assert "Invalid email" in result["error"]["message"]

    def test_invalid_phone(self):
        data = {"name": "Alice", "email": "alice@example.com", "phone": "abc"}
        result = json.loads(create_user(data))
        assert result["status"] == "error"
        assert "Invalid phone" in result["error"]["message"]

    def test_no_phone_skips_validation(self):
        data = {"name": "Alice", "email": "alice@example.com"}
        result = json.loads(create_user(data))
        assert result["status"] == "success"

    def test_xss_in_name_sanitized(self):
        data = {"name": "<script>alert('x')</script>Bob", "email": "bob@example.com"}
        result = json.loads(create_user(data))
        assert result["status"] == "success"
        assert "<script>" not in result["data"]["name"]


class TestListUsers:
    def test_default_pagination(self):
        result = json.loads(list_users())
        assert result["status"] == "success"
        assert "items" in result["data"]
        assert result["data"]["total"] == 50

    def test_custom_page(self):
        result = json.loads(list_users(page=2, per_page=10))
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 10

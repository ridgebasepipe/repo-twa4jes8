from src.utils.validation import validate_email, validate_phone


class TestValidateEmail:
    def test_valid_emails(self):
        assert validate_email("user@example.com") is True
        assert validate_email("user.name@example.co.uk") is True
        assert validate_email("user+tag@example.com") is True

    def test_invalid_emails(self):
        assert validate_email("") is False
        assert validate_email(None) is False
        assert validate_email(123) is False
        assert validate_email("not-an-email") is False
        assert validate_email("@example.com") is False
        assert validate_email("user@") is False
        assert validate_email("user@.com") is False


class TestValidatePhone:
    def test_valid_phones(self):
        assert validate_phone("+12345678901") is True
        assert validate_phone("1234567890") is True
        assert validate_phone("+1 (234) 567-8901") is True

    def test_invalid_phones(self):
        assert validate_phone("") is False
        assert validate_phone(None) is False
        assert validate_phone(123) is False
        assert validate_phone("123") is False
        assert validate_phone("abcdefghij") is False

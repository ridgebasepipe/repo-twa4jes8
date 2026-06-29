import json

from src.services.notification_service import (
    list_notifications,
    send_email_notification,
    send_sms_notification,
)


class TestSendEmailNotification:
    def test_successful_email(self):
        result = json.loads(
            send_email_notification("user@example.com", "Hello", "Body text")
        )
        assert result["status"] == "success"
        assert result["data"]["type"] == "email"
        assert result["data"]["to"] == "user@example.com"
        assert result["data"]["subject"] == "Hello"
        assert result["message"] == "Email sent successfully"

    def test_invalid_email(self):
        result = json.loads(
            send_email_notification("not-an-email", "Hello", "Body text")
        )
        assert result["status"] == "error"
        assert "Invalid email" in result["error"]["message"]

    def test_empty_subject(self):
        result = json.loads(send_email_notification("user@example.com", "", "Body"))
        assert result["status"] == "error"
        assert "Subject is required" in result["error"]["message"]

    def test_xss_in_subject_sanitized(self):
        result = json.loads(
            send_email_notification(
                "user@example.com", "<script>alert('x')</script>Hi", "Body"
            )
        )
        assert result["status"] == "success"
        assert "<script>" not in result["data"]["subject"]

    def test_empty_body_allowed(self):
        result = json.loads(
            send_email_notification("user@example.com", "Subject", "")
        )
        assert result["status"] == "success"


class TestSendSmsNotification:
    def test_successful_sms(self):
        result = json.loads(send_sms_notification("+1234567890", "Hello!"))
        assert result["status"] == "success"
        assert result["data"]["type"] == "sms"
        assert result["data"]["to"] == "+1234567890"
        assert result["message"] == "SMS sent successfully"

    def test_invalid_phone(self):
        result = json.loads(send_sms_notification("abc", "Hello!"))
        assert result["status"] == "error"
        assert "Invalid phone" in result["error"]["message"]

    def test_empty_message(self):
        result = json.loads(send_sms_notification("+1234567890", ""))
        assert result["status"] == "error"
        assert "Message text is required" in result["error"]["message"]

    def test_xss_in_message_sanitized(self):
        result = json.loads(
            send_sms_notification("+1234567890", "<script>alert('x')</script>Hi")
        )
        assert result["status"] == "success"
        assert "<script>" not in result["data"]["message"]


class TestListNotifications:
    def test_default_pagination(self):
        result = json.loads(list_notifications())
        assert result["status"] == "success"
        assert "items" in result["data"]
        assert result["data"]["total"] == 30

    def test_custom_page(self):
        result = json.loads(list_notifications(page=2, per_page=5))
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 5

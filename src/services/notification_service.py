from datetime import datetime, timezone

from src.utils.logging_config import get_logger
from src.utils.pagination import paginate_results
from src.utils.response import format_api_response, format_error_response
from src.utils.sanitization import sanitize_string
from src.utils.validation import validate_email, validate_phone

logger = get_logger(__name__)


def send_email_notification(to_email, subject, body):
    logger.info("Sending email to: %s, subject: %s", to_email, subject)

    if not validate_email(to_email):
        return format_error_response(
            "Invalid email address", error_code="VALIDATION_ERROR"
        )

    subject = sanitize_string(subject)
    body = sanitize_string(body)

    if not subject:
        return format_error_response(
            "Subject is required", error_code="VALIDATION_ERROR"
        )

    notification = {
        "id": "notif-email-1",
        "type": "email",
        "to": to_email,
        "subject": subject,
        "body": body,
        "sent_at": datetime.now(timezone.utc).isoformat(),
    }
    return format_api_response(notification, message="Email sent successfully")


def send_sms_notification(to_phone, message_text):
    logger.info("Sending SMS to: %s", to_phone)

    if not validate_phone(to_phone):
        return format_error_response(
            "Invalid phone number", error_code="VALIDATION_ERROR"
        )

    message_text = sanitize_string(message_text)

    if not message_text:
        return format_error_response(
            "Message text is required", error_code="VALIDATION_ERROR"
        )

    notification = {
        "id": "notif-sms-1",
        "type": "sms",
        "to": to_phone,
        "message": message_text,
        "sent_at": datetime.now(timezone.utc).isoformat(),
    }
    return format_api_response(notification, message="SMS sent successfully")


def list_notifications(page=1, per_page=20):
    logger.info("Listing notifications - page: %d, per_page: %d", page, per_page)
    try:
        notifications = [
            {
                "id": f"notif-{i}",
                "type": "email" if i % 2 == 0 else "sms",
                "status": "sent",
            }
            for i in range(30)
        ]
        result = paginate_results(notifications, page, per_page)
        return format_api_response(result)
    except Exception as e:
        logger.error("Error listing notifications: %s", str(e))
        return format_error_response(str(e), error_code="NOTIFICATION_LIST_ERROR")

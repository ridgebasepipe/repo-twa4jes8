from datetime import datetime, timezone

from src.utils.logging_config import get_logger
from src.utils.pagination import paginate_results
from src.utils.response import format_api_response, format_error_response
from src.utils.retry import retry_operation
from src.utils.sanitization import sanitize_string
from src.utils.security import mask_card_number
from src.utils.validation import validate_email

logger = get_logger(__name__)


def validate_card_number(card_number):
    if not card_number or not isinstance(card_number, str):
        return False
    cleaned = card_number.replace(" ", "").replace("-", "")
    if not cleaned.isdigit() or len(cleaned) not in (13, 14, 15, 16):
        return False
    total = 0
    reverse_digits = cleaned[::-1]
    for i, digit in enumerate(reverse_digits):
        n = int(digit)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def validate_payment_amount(amount):
    if not isinstance(amount, (int, float)):
        return False
    return amount > 0


def process_payment(data):
    logger.info(
        "Processing payment for order: %s, card: %s",
        data.get("order_id"),
        mask_card_number(data.get("card_number", "")),
    )

    order_id = data.get("order_id", "")
    amount = data.get("amount", 0)
    card_number = data.get("card_number", "")
    email = data.get("email", "")

    if not order_id:
        return format_error_response(
            "Order ID is required", error_code="VALIDATION_ERROR"
        )
    if not validate_payment_amount(amount):
        return format_error_response(
            "Invalid payment amount", error_code="VALIDATION_ERROR"
        )
    if not validate_card_number(card_number):
        return format_error_response(
            "Invalid card number", error_code="VALIDATION_ERROR"
        )
    if email and not validate_email(email):
        return format_error_response(
            "Invalid email address", error_code="VALIDATION_ERROR"
        )

    def _charge():
        return {
            "id": "payment-1",
            "order_id": order_id,
            "amount": amount,
            "status": "completed",
            "processed_at": datetime.now(timezone.utc).isoformat(),
        }

    try:
        result = retry_operation(_charge, max_retries=3, delay=0.5)
        return format_api_response(result, message="Payment processed successfully")
    except Exception as e:
        logger.error("Payment processing failed: %s", str(e))
        return format_error_response(str(e), error_code="PAYMENT_PROCESSING_ERROR")


def refund_payment(payment_id, reason=""):
    logger.info("Refunding payment: %s", payment_id)

    if not payment_id:
        return format_error_response(
            "Payment ID is required", error_code="VALIDATION_ERROR"
        )

    reason = sanitize_string(reason)

    refund = {
        "id": "refund-1",
        "payment_id": payment_id,
        "reason": reason,
        "status": "refunded",
        "refunded_at": datetime.now(timezone.utc).isoformat(),
    }
    return format_api_response(refund, message="Payment refunded successfully")


def list_payments(page=1, per_page=20):
    logger.info("Listing payments - page: %d, per_page: %d", page, per_page)
    try:
        payments = [
            {
                "id": f"payment-{i}",
                "order_id": f"order-{i}",
                "amount": 25.0 * i,
                "status": "completed",
            }
            for i in range(60)
        ]
        result = paginate_results(payments, page, per_page)
        return format_api_response(result)
    except Exception as e:
        logger.error("Error listing payments: %s", str(e))
        return format_error_response(str(e), error_code="PAYMENT_LIST_ERROR")

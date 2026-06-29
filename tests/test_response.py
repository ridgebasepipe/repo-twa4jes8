import json

from src.utils.response import format_api_response, format_error_response


class TestFormatApiResponse:
    def test_basic_response(self):
        result = json.loads(format_api_response({"key": "value"}))
        assert result["status"] == "success"
        assert result["data"] == {"key": "value"}
        assert "timestamp" in result
        assert "message" not in result

    def test_with_message(self):
        result = json.loads(
            format_api_response({"key": "value"}, message="Done")
        )
        assert result["message"] == "Done"

    def test_custom_status(self):
        result = json.loads(
            format_api_response([], status="partial")
        )
        assert result["status"] == "partial"


class TestFormatErrorResponse:
    def test_basic_error_hides_internal_details(self):
        result = json.loads(format_error_response("Something went wrong"))
        assert result["status"] == "error"
        assert result["error"]["message"] == "An internal error occurred"
        assert "code" not in result["error"]
        assert "timestamp" in result

    def test_validation_error_shows_message(self):
        result = json.loads(
            format_error_response("Bad input", error_code="VALIDATION_ERROR")
        )
        assert result["error"]["message"] == "Bad input"
        assert result["error"]["code"] == "VALIDATION_ERROR"

    def test_custom_status(self):
        result = json.loads(
            format_error_response("Warning", status="warning")
        )
        assert result["status"] == "warning"

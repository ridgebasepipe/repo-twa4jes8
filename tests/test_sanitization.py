from src.utils.sanitization import generate_slug, sanitize_string


class TestSanitizeString:
    def test_strips_whitespace(self):
        assert sanitize_string("  hello  ") == "hello"

    def test_removes_html_tags(self):
        assert sanitize_string("<b>bold</b>") == "bold"
        assert sanitize_string("<script>alert('xss')</script>") == "alert(&#x27;xss&#x27;)"

    def test_collapses_whitespace(self):
        assert sanitize_string("hello   world") == "hello world"

    def test_non_string_returns_empty(self):
        assert sanitize_string(None) == ""
        assert sanitize_string(123) == ""
        assert sanitize_string([]) == ""

    def test_combined(self):
        assert sanitize_string("  <b>hello</b>   world  ") == "hello world"

    def test_removes_event_handlers(self):
        assert "onclick" not in sanitize_string('<div onclick="evil()">test</div>')

    def test_removes_javascript_protocol(self):
        assert "javascript" not in sanitize_string("javascript:alert(1)")


class TestGenerateSlug:
    def test_basic_slug(self):
        assert generate_slug("Hello World") == "hello-world"

    def test_special_characters(self):
        assert generate_slug("Hello, World!") == "hello-world"

    def test_multiple_spaces(self):
        assert generate_slug("hello   world") == "hello-world"

    def test_leading_trailing_hyphens(self):
        assert generate_slug("--hello--") == "hello"

    def test_preserves_numbers(self):
        assert generate_slug("Product 42") == "product-42"

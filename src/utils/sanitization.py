import html
import re


def sanitize_string(value):
    if not isinstance(value, str):
        return ""
    value = value.strip()
    value = re.sub(r"<[^>]*?>", "", value)
    value = re.sub(r"on\w+\s*=", "", value, flags=re.IGNORECASE)
    value = re.sub(r"javascript\s*:", "", value, flags=re.IGNORECASE)
    value = re.sub(r"\s+", " ", value)
    value = html.escape(value, quote=True)
    return value


def generate_slug(name):
    slug = name.lower().strip()
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)
    slug = re.sub(r"[\s]+", "-", slug)
    slug = re.sub(r"-+", "-", slug)
    return slug.strip("-")


import re


def validate_description(value):
    """Allow letters, numbers, spaces and basic punctuation."""
    pattern = r"^[A-Za-zА-Яа-яЁё0-9\s.,'_-]{2,100}$"
    return bool(re.fullmatch(pattern, value.strip()))


def validate_category(value):
    """Allow letters and spaces in category names."""
    pattern = r"^[A-Za-zА-Яа-яЁё\s&-]{2,40}$"
    return bool(re.fullmatch(pattern, value.strip()))


def validate_month(value):
    """Validate YYYY-MM format."""
    return bool(re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", value))

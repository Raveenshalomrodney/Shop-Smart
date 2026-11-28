"""Demo payment validation helpers. Nothing is charged and card details are never stored."""
import re
from datetime import date


def luhn_ok(number):
    """Standard Luhn checksum used by real card numbers."""
    if not number.isdigit():
        return False
    total = 0
    for i, ch in enumerate(reversed(number)):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def clean_card_number(text):
    return re.sub(r"[\s-]", "", text or "")


def valid_card_number(number):
    return 13 <= len(number) <= 19 and luhn_ok(number)


def valid_upi(text):
    return bool(re.fullmatch(r"[A-Za-z0-9._\-]{2,}@[A-Za-z]{2,}", (text or "").strip()))


def valid_expiry(text, today=None):
    today = today or date.today()
    m = re.fullmatch(r"(\d{2})\s*/\s*(\d{2})", (text or "").strip())
    if not m:
        return False
    month, year = int(m.group(1)), 2000 + int(m.group(2))
    if not 1 <= month <= 12:
        return False
    return (year, month) >= (today.year, today.month)


def valid_cvv(text):
    return bool(re.fullmatch(r"\d{3,4}", (text or "").strip()))


def valid_phone(text):
    return bool(re.fullmatch(r"\d{10}", (text or "").strip()))


def valid_pincode(text):
    return bool(re.fullmatch(r"\d{6}", (text or "").strip()))

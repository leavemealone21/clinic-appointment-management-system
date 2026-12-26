import re
from datetime import date

_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
_LETTERS = str.maketrans({"ي": "ی", "ك": "ک"})


def normalize_digits(text: str) -> str:
    return text.translate(_DIGITS)


def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.translate(_LETTERS)).strip()


def normalize_search(text: str) -> str:
    return normalize_digits(clean_text(text)).replace("\u200c", "").lower()


def parse_iso_date(text: str, label: str = "تاریخ") -> date:
    value = normalize_digits(text).strip()
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"{label} را به شکل YYYY-MM-DD وارد کنید.") from None

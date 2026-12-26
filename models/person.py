import re
from dataclasses import dataclass
from utils.text import clean_text, normalize_digits


@dataclass(kw_only=True)
class Person:
    name: str
    phone: str
    id: int | None = None

    def __post_init__(self):
        self.name = clean_text(self.name)
        self.phone = re.sub(r"[\s\-]", "", normalize_digits(self.phone))
        if not self.name:
            raise ValueError("نام نمی‌تواند خالی باشد.")
        if not (self.phone.isascii() and self.phone.isdigit() and 8 <= len(self.phone) <= 15):
            raise ValueError("شماره تماس نامعتبر است (فقط رقم، بین ۸ تا ۱۵ رقم).")

    def describe(self) -> str:
        """متن نمایشی؛ کلاس‌های فرزند می‌توانند آن را بازنویسی کنند."""
        return f"{self.name} ({self.phone})"

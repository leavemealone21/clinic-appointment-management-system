from dataclasses import dataclass

from utils.text import clean_text, normalize_digits
from .person import Person


@dataclass(kw_only=True)
class Doctor(Person):
    specialty: str
    medical_code: str = "" 

    def __post_init__(self):
        super().__post_init__()
        self.specialty = clean_text(self.specialty)
        self.medical_code = normalize_digits(self.medical_code).strip()
        if not self.specialty:
            raise ValueError("تخصص نمی‌تواند خالی باشد.")
        if self.medical_code and not (
                self.medical_code.isascii() and self.medical_code.isdigit()
                and 3 <= len(self.medical_code) <= 10):
            raise ValueError("شماره نظام پزشکی باید بین ۳ تا ۱۰ رقم باشد.")

    def describe(self) -> str:
        return f"دکتر {self.name} - {self.specialty} ({self.phone})"

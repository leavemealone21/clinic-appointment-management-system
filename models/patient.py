from dataclasses import dataclass
from datetime import date

from utils.text import normalize_digits, parse_iso_date
from .person import Person
from .validators import is_valid_national_id


@dataclass(kw_only=True)
class Patient(Person):
    national_id: str = ""              
    birth_date: date | str | None = None  

    def __post_init__(self):
        super().__post_init__()
        self.national_id = normalize_digits(self.national_id).strip()
        if self.national_id and not is_valid_national_id(self.national_id):
            raise ValueError("کد ملی نامعتبر است.")

        if isinstance(self.birth_date, str):
            text = self.birth_date.strip()
            self.birth_date = parse_iso_date(text, "تاریخ تولد") if text else None
        if self.birth_date is not None and self.birth_date > date.today():
            raise ValueError("تاریخ تولد نمی‌تواند در آینده باشد.")

    @property
    def age(self) -> int | None:
        if self.birth_date is None:
            return None
        today = date.today()
        had_birthday = (today.month, today.day) >= (self.birth_date.month, self.birth_date.day)
        return today.year - self.birth_date.year - (0 if had_birthday else 1)

    def describe(self) -> str:
        return f"بیمار: {self.name} ({self.phone})"

from dataclasses import dataclass
from datetime import date as _date
from datetime import time as _time
from enum import Enum

from utils.text import normalize_digits


class AppointmentStatus(str, Enum):
    PENDING = "pending"
    DONE = "done"
    CANCELLED = "cancelled"

    @property
    def label(self) -> str:
        return {
            AppointmentStatus.PENDING: "در انتظار",
            AppointmentStatus.DONE: "انجام‌شده",
            AppointmentStatus.CANCELLED: "لغوشده",
        }[self]


@dataclass(kw_only=True)
class Appointment:
    doctor_id: int
    patient_id: int
    date: _date
    time: _time = _time(9, 0)
    status: AppointmentStatus = AppointmentStatus.PENDING
    note: str = ""
    id: int | None = None

    def __post_init__(self):
        if isinstance(self.date, str):  
            self.date = _date.fromisoformat(normalize_digits(self.date).strip())
        if isinstance(self.time, str):  
            self.time = _time.fromisoformat(normalize_digits(self.time).strip())
        self.time = self.time.replace(second=0, microsecond=0)
        if not isinstance(self.status, AppointmentStatus):
            self.status = AppointmentStatus(self.status)
        self.note = self.note.strip()

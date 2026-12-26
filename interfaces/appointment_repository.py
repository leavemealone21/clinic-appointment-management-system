from abc import ABC, abstractmethod
from datetime import date, time

from models import Appointment, AppointmentStatus


class IAppointmentRepository(ABC):
    @abstractmethod
    def add(self, appointment: Appointment) -> Appointment:...

    @abstractmethod
    def get_by_id(self, appointment_id: int) -> Appointment | None: ...

    @abstractmethod
    def list_all(self) -> list[Appointment]:...

    @abstractmethod
    def update_status(self, appointment_id: int, status: AppointmentStatus) -> bool: ...

    @abstractmethod
    def delete(self, appointment_id: int) -> bool:...

    @abstractmethod
    def exists(self, doctor_id: int, on_date: date, at_time: time) -> bool:...

    @abstractmethod
    def has_for_doctor(self, doctor_id: int) -> bool:...

    @abstractmethod
    def has_for_patient(self, patient_id: int) -> bool:...

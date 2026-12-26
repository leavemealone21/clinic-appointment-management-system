from dataclasses import dataclass
from datetime import date as _date
from datetime import datetime
from datetime import time as _time

from config import CLINIC_CLOSE, CLINIC_OPEN
from interfaces import (IAppointmentRepository, IDoctorRepository,
                        INotifier, IPatientRepository)
from models import Appointment, AppointmentStatus
from utils.text import normalize_search


@dataclass(frozen=True)
class AppointmentDetail:
    id: int
    doctor_name: str
    patient_name: str
    date: _date
    time: _time
    status: AppointmentStatus
    note: str


class AppointmentService:
    def __init__(self, appointments: IAppointmentRepository,
                 doctors: IDoctorRepository,
                 patients: IPatientRepository,
                 notifier: INotifier):
        self._appointments = appointments
        self._doctors = doctors
        self._patients = patients
        self._notifier = notifier

    def book(self, doctor_id: int, patient_id: int, on_date: _date,
             at_time: _time, note: str = "") -> Appointment:
        doctor = self._doctors.get_by_id(doctor_id)
        if doctor is None:
            raise ValueError("پزشک انتخاب‌شده وجود ندارد.")
        patient = self._patients.get_by_id(patient_id)
        if patient is None:
            raise ValueError("بیمار انتخاب‌شده وجود ندارد.")

        at_time = at_time.replace(second=0, microsecond=0)
        if not (CLINIC_OPEN <= at_time < CLINIC_CLOSE):
            raise ValueError(
                f"ساعت کاری درمانگاه {CLINIC_OPEN:%H:%M} تا {CLINIC_CLOSE:%H:%M} است.")
        if on_date < _date.today():
            raise ValueError("تاریخ نوبت نمی‌تواند در گذشته باشد.")
        if datetime.combine(on_date, at_time) < datetime.now():
            raise ValueError("ساعت انتخاب‌شده گذشته است.")
        if self._appointments.exists(doctor_id, on_date, at_time):
            raise ValueError("این پزشک در این تاریخ و ساعت نوبت دیگری دارد.")

        saved = self._appointments.add(Appointment(
            doctor_id=doctor_id, patient_id=patient_id,
            date=on_date, time=at_time, note=note))
        self._notifier.notify(
            patient,
            f"نوبت شما نزد {doctor.describe()} در تاریخ {on_date} ساعت "
            f"{at_time:%H:%M} ثبت شد.")
        return saved

    def set_status(self, appointment_id: int, status: AppointmentStatus) -> Appointment:
        appointment = self._appointments.get_by_id(appointment_id)
        if appointment is None:
            raise ValueError("نوبت موردنظر پیدا نشد.")
        if appointment.status == status:
            return appointment

        if status == AppointmentStatus.DONE and appointment.date > _date.today():
            raise ValueError("نوبت‌های آینده را نمی‌توان «انجام‌شده» علامت زد.")
        if (appointment.status == AppointmentStatus.CANCELLED
                and self._appointments.exists(
                    appointment.doctor_id, appointment.date, appointment.time)):
            raise ValueError("این بازه دوباره رزرو شده است؛ نوبت را نمی‌توان از لغو درآورد.")

        self._appointments.update_status(appointment_id, status)
        appointment.status = status

        if status == AppointmentStatus.CANCELLED:
            patient = self._patients.get_by_id(appointment.patient_id)
            if patient is not None:
                self._notifier.notify(
                    patient,
                    f"نوبت شما در تاریخ {appointment.date} ساعت "
                    f"{appointment.time:%H:%M} لغو شد.")
        return appointment

    def delete(self, appointment_id: int) -> None:
        if not self._appointments.delete(appointment_id):
            raise ValueError("نوبت موردنظر پیدا نشد.")

    def _to_details(self, items: list[Appointment]) -> list[AppointmentDetail]:
        doctors = {d.id: d for d in self._doctors.list_all()}
        patients = {p.id: p for p in self._patients.list_all()}
        return [
            AppointmentDetail(
                id=a.id,
                doctor_name=doctors[a.doctor_id].name if a.doctor_id in doctors else "؟",
                patient_name=patients[a.patient_id].name if a.patient_id in patients else "؟",
                date=a.date, time=a.time, status=a.status, note=a.note)
            for a in items
        ]

    def list_details(self, query: str = "",
                     status: AppointmentStatus | None = None) -> list[AppointmentDetail]:
        items = self._appointments.list_all()
        if status is not None:
            items = [a for a in items if a.status == status]
        details = self._to_details(items)
        q = normalize_search(query)
        if q:
            details = [d for d in details if q in normalize_search(" ".join((
                d.doctor_name, d.patient_name, d.date.isoformat(),
                f"{d.time:%H:%M}", d.status.label, d.note)))]
        return details

    def upcoming(self, limit: int = 8) -> list[AppointmentDetail]:
        today = _date.today()
        items = [a for a in self._appointments.list_all()
                 if a.status == AppointmentStatus.PENDING and a.date >= today]
        return self._to_details(items[:limit])

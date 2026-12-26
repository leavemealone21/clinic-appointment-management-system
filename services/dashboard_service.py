from dataclasses import dataclass
from datetime import date

from interfaces import IAppointmentRepository, IDoctorRepository, IPatientRepository
from models import AppointmentStatus


@dataclass(frozen=True)
class Stats:
    doctors: int
    patients: int
    today: int       
    upcoming: int    
    done: int
    cancelled: int


class DashboardService:
    def __init__(self, doctors: IDoctorRepository, patients: IPatientRepository,
                 appointments: IAppointmentRepository):
        self._doctors = doctors
        self._patients = patients
        self._appointments = appointments

    def stats(self) -> Stats:
        today = date.today()
        items = self._appointments.list_all()
        return Stats(
            doctors=len(self._doctors.list_all()),
            patients=len(self._patients.list_all()),
            today=sum(1 for a in items
                      if a.date == today and a.status != AppointmentStatus.CANCELLED),
            upcoming=sum(1 for a in items
                         if a.status == AppointmentStatus.PENDING and a.date >= today),
            done=sum(1 for a in items if a.status == AppointmentStatus.DONE),
            cancelled=sum(1 for a in items if a.status == AppointmentStatus.CANCELLED),
        )

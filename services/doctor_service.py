from interfaces import IAppointmentRepository, IDoctorRepository
from models import Doctor
from utils.text import normalize_search


class DoctorService:
    def __init__(self, repo: IDoctorRepository,
                 appointments: IAppointmentRepository):
        self._repo = repo
        self._appointments = appointments

    def _ensure_unique_code(self, doctor: Doctor) -> None:
        if not doctor.medical_code:
            return
        for other in self._repo.list_all():
            if other.medical_code == doctor.medical_code and other.id != doctor.id:
                raise ValueError("پزشک دیگری با این شماره نظام پزشکی ثبت شده است.")

    def register(self, name: str, specialty: str, phone: str,
                 medical_code: str = "") -> Doctor:
        doctor = Doctor(name=name, specialty=specialty, phone=phone,
                        medical_code=medical_code)
        self._ensure_unique_code(doctor)
        return self._repo.add(doctor)

    def update(self, doctor_id: int, name: str, specialty: str, phone: str,
               medical_code: str = "") -> Doctor:
        doctor = Doctor(id=doctor_id, name=name, specialty=specialty,
                        phone=phone, medical_code=medical_code)
        self._ensure_unique_code(doctor)
        if not self._repo.update(doctor):
            raise ValueError("پزشک موردنظر پیدا نشد.")
        return doctor

    def delete(self, doctor_id: int) -> None:
        if self._appointments.has_for_doctor(doctor_id):
            raise ValueError("این پزشک نوبت ثبت‌شده دارد؛ ابتدا نوبت‌هایش را حذف کنید.")
        if not self._repo.delete(doctor_id):
            raise ValueError("پزشک موردنظر پیدا نشد.")

    def list_all(self) -> list[Doctor]:
        return self._repo.list_all()

    def search(self, query: str = "") -> list[Doctor]:
        """جستجو در نام، تخصص، تلفن و شماره نظام پزشکی."""
        q = normalize_search(query)
        if not q:
            return self._repo.list_all()
        return [d for d in self._repo.list_all()
                if q in normalize_search(" ".join(
                    (d.name, d.specialty, d.phone, d.medical_code)))]

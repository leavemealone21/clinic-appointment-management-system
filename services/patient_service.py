from datetime import date
from interfaces import IAppointmentRepository, IPatientRepository
from models import Patient
from utils.text import normalize_search

class PatientService:
    def __init__(self, repo: IPatientRepository,
                 appointments: IAppointmentRepository):
        self._repo = repo
        self._appointments = appointments

    def _ensure_unique_national_id(self, patient: Patient) -> None:
        if not patient.national_id:
            return
        for other in self._repo.list_all():
            if other.national_id == patient.national_id and other.id != patient.id:
                raise ValueError("بیمار دیگری با این کد ملی ثبت شده است.")

    def register(self, name: str, phone: str, national_id: str = "",
                 birth_date: date | str | None = None) -> Patient:
        patient = Patient(name=name, phone=phone, national_id=national_id,
                          birth_date=birth_date)
        self._ensure_unique_national_id(patient)
        return self._repo.add(patient)

    def update(self, patient_id: int, name: str, phone: str, national_id: str = "",
               birth_date: date | str | None = None) -> Patient:
        patient = Patient(id=patient_id, name=name, phone=phone,
                          national_id=national_id, birth_date=birth_date)
        self._ensure_unique_national_id(patient)
        if not self._repo.update(patient):
            raise ValueError("بیمار موردنظر پیدا نشد.")
        return patient

    def delete(self, patient_id: int) -> None:
        if self._appointments.has_for_patient(patient_id):
            raise ValueError("این بیمار نوبت ثبت‌شده دارد؛ ابتدا نوبت‌هایش را حذف کنید.")
        if not self._repo.delete(patient_id):
            raise ValueError("بیمار موردنظر پیدا نشد.")

    def list_all(self) -> list[Patient]:
        return self._repo.list_all()

    def search(self, query: str = "") -> list[Patient]:
        """جستجو در نام، تلفن و کد ملی."""
        q = normalize_search(query)
        if not q:
            return self._repo.list_all()
        return [p for p in self._repo.list_all()
                if q in normalize_search(" ".join((p.name, p.phone, p.national_id)))]

from abc import ABC, abstractmethod

from models import Patient


class IPatientRepository(ABC):

    @abstractmethod
    def add(self, patient: Patient) -> Patient:...

    @abstractmethod
    def get_by_id(self, patient_id: int) -> Patient | None:...

    @abstractmethod
    def list_all(self) -> list[Patient]: ...

    @abstractmethod
    def update(self, patient: Patient) -> bool:...

    @abstractmethod
    def delete(self, patient_id: int) -> bool:...

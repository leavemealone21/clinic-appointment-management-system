from abc import ABC, abstractmethod

from models import Doctor


class IDoctorRepository(ABC):

    @abstractmethod
    def add(self, doctor: Doctor) -> Doctor:...

    @abstractmethod
    def get_by_id(self, doctor_id: int) -> Doctor | None: ...

    @abstractmethod
    def list_all(self) -> list[Doctor]: ...

    @abstractmethod
    def update(self, doctor: Doctor) -> bool:...

    @abstractmethod
    def delete(self, doctor_id: int) -> bool:...

from abc import ABC, abstractmethod

from models import Person


class INotifier(ABC):

    @abstractmethod
    def notify(self, recipient: Person, message: str) -> None: ...

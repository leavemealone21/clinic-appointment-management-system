from interfaces import INotifier
from models import Person

class CompositeNotifier(INotifier):

    def __init__(self, notifiers: list[INotifier]):
        self._notifiers = list(notifiers)

    def notify(self, recipient: Person, message: str) -> None:
        for n in self._notifiers:
            n.notify(recipient, message)

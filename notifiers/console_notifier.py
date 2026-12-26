from interfaces import INotifier
from models import Person

class ConsoleNotifier(INotifier):
    def notify(self, recipient: Person, message: str) -> None:
        print(f"[اطلاع‌رسانی به {recipient.name} - {recipient.phone}] {message}")

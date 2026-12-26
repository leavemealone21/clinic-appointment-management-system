from datetime import datetime
from interfaces import INotifier
from models import Person

class FileNotifier(INotifier):
    def __init__(self, path: str = "notifications.log"):
        self._path = path

    def notify(self, recipient: Person, message: str) -> None:
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(self._path, "a", encoding="utf-8") as f:
            f.write(f"{stamp} | {recipient.phone} | {recipient.name} | {message}\n")

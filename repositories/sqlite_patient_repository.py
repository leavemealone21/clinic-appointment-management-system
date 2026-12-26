from dataclasses import replace

from interfaces import IPatientRepository
from models import Patient
from .database import Database


class SqlitePatientRepository(IPatientRepository):
    def __init__(self, db: Database):
        self._conn = db.conn

    @staticmethod
    def _to_model(row) -> Patient:
        return Patient(id=row["id"], name=row["name"], phone=row["phone"],
                       national_id=row["national_id"],
                       birth_date=row["birth_date"] or None)

    @staticmethod
    def _birth(patient: Patient) -> str:
        return patient.birth_date.isoformat() if patient.birth_date else ""

    def add(self, patient: Patient) -> Patient:
        cur = self._conn.execute(
            "INSERT INTO patients (name, phone, national_id, birth_date) VALUES (?, ?, ?, ?)",
            (patient.name, patient.phone, patient.national_id, self._birth(patient)),
        )
        self._conn.commit()
        return replace(patient, id=cur.lastrowid)

    def get_by_id(self, patient_id: int) -> Patient | None:
        row = self._conn.execute(
            "SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone()
        return self._to_model(row) if row else None

    def list_all(self) -> list[Patient]:
        rows = self._conn.execute("SELECT * FROM patients ORDER BY id").fetchall()
        return [self._to_model(r) for r in rows]

    def update(self, patient: Patient) -> bool:
        cur = self._conn.execute(
            "UPDATE patients SET name = ?, phone = ?, national_id = ?, birth_date = ? WHERE id = ?",
            (patient.name, patient.phone, patient.national_id,
             self._birth(patient), patient.id),
        )
        self._conn.commit()
        return cur.rowcount > 0

    def delete(self, patient_id: int) -> bool:
        cur = self._conn.execute("DELETE FROM patients WHERE id = ?", (patient_id,))
        self._conn.commit()
        return cur.rowcount > 0

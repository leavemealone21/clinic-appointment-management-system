from dataclasses import replace

from interfaces import IDoctorRepository
from models import Doctor
from .database import Database


class SqliteDoctorRepository(IDoctorRepository):
    def __init__(self, db: Database):
        self._conn = db.conn

    @staticmethod
    def _to_model(row) -> Doctor:
        return Doctor(id=row["id"], name=row["name"],
                      specialty=row["specialty"], phone=row["phone"],
                      medical_code=row["medical_code"])

    def add(self, doctor: Doctor) -> Doctor:
        cur = self._conn.execute(
            "INSERT INTO doctors (name, specialty, phone, medical_code) VALUES (?, ?, ?, ?)",
            (doctor.name, doctor.specialty, doctor.phone, doctor.medical_code),
        )
        self._conn.commit()
        return replace(doctor, id=cur.lastrowid)

    def get_by_id(self, doctor_id: int) -> Doctor | None:
        row = self._conn.execute(
            "SELECT * FROM doctors WHERE id = ?", (doctor_id,)).fetchone()
        return self._to_model(row) if row else None

    def list_all(self) -> list[Doctor]:
        rows = self._conn.execute("SELECT * FROM doctors ORDER BY id").fetchall()
        return [self._to_model(r) for r in rows]

    def update(self, doctor: Doctor) -> bool:
        cur = self._conn.execute(
            "UPDATE doctors SET name = ?, specialty = ?, phone = ?, medical_code = ? WHERE id = ?",
            (doctor.name, doctor.specialty, doctor.phone, doctor.medical_code, doctor.id),
        )
        self._conn.commit()
        return cur.rowcount > 0

    def delete(self, doctor_id: int) -> bool:
        cur = self._conn.execute("DELETE FROM doctors WHERE id = ?", (doctor_id,))
        self._conn.commit()
        return cur.rowcount > 0

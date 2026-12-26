from dataclasses import replace
from datetime import date, time

from interfaces import IAppointmentRepository
from models import Appointment, AppointmentStatus
from .database import Database


class SqliteAppointmentRepository(IAppointmentRepository):
    def __init__(self, db: Database):
        self._conn = db.conn

    @staticmethod
    def _to_model(row) -> Appointment:
        return Appointment(id=row["id"], doctor_id=row["doctor_id"],
                           patient_id=row["patient_id"], date=row["date"],
                           time=row["time"], status=row["status"], note=row["note"])

    def add(self, appointment: Appointment) -> Appointment:
        cur = self._conn.execute(
            "INSERT INTO appointments (doctor_id, patient_id, date, time, status, note) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (appointment.doctor_id, appointment.patient_id,
             appointment.date.isoformat(), appointment.time.strftime("%H:%M"),
             appointment.status.value, appointment.note),
        )
        self._conn.commit()
        return replace(appointment, id=cur.lastrowid)

    def get_by_id(self, appointment_id: int) -> Appointment | None:
        row = self._conn.execute(
            "SELECT * FROM appointments WHERE id = ?", (appointment_id,)).fetchone()
        return self._to_model(row) if row else None

    def list_all(self) -> list[Appointment]:
        rows = self._conn.execute(
            "SELECT * FROM appointments ORDER BY date, time, id").fetchall()
        return [self._to_model(r) for r in rows]

    def update_status(self, appointment_id: int, status: AppointmentStatus) -> bool:
        cur = self._conn.execute(
            "UPDATE appointments SET status = ? WHERE id = ?",
            (status.value, appointment_id))
        self._conn.commit()
        return cur.rowcount > 0

    def delete(self, appointment_id: int) -> bool:
        cur = self._conn.execute(
            "DELETE FROM appointments WHERE id = ?", (appointment_id,))
        self._conn.commit()
        return cur.rowcount > 0

    def exists(self, doctor_id: int, on_date: date, at_time: time) -> bool:
        row = self._conn.execute(
            "SELECT 1 FROM appointments "
            "WHERE doctor_id = ? AND date = ? AND time = ? AND status != ? LIMIT 1",
            (doctor_id, on_date.isoformat(), at_time.strftime("%H:%M"),
             AppointmentStatus.CANCELLED.value),
        ).fetchone()
        return row is not None

    def has_for_doctor(self, doctor_id: int) -> bool:
        row = self._conn.execute(
            "SELECT 1 FROM appointments WHERE doctor_id = ? LIMIT 1", (doctor_id,)
        ).fetchone()
        return row is not None

    def has_for_patient(self, patient_id: int) -> bool:
        row = self._conn.execute(
            "SELECT 1 FROM appointments WHERE patient_id = ? LIMIT 1", (patient_id,)
        ).fetchone()
        return row is not None

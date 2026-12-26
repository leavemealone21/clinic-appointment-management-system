import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS doctors (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT NOT NULL,
    specialty    TEXT NOT NULL,
    phone        TEXT NOT NULL,
    medical_code TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS patients (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    phone       TEXT NOT NULL,
    national_id TEXT NOT NULL DEFAULT '',
    birth_date  TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS appointments (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    doctor_id  INTEGER NOT NULL REFERENCES doctors(id),
    patient_id INTEGER NOT NULL REFERENCES patients(id),
    date       TEXT NOT NULL,
    time       TEXT NOT NULL DEFAULT '09:00',
    status     TEXT NOT NULL DEFAULT 'pending',
    note       TEXT NOT NULL DEFAULT ''
);
"""

MIGRATIONS = [
    ("doctors", "medical_code", "TEXT NOT NULL DEFAULT ''"),
    ("patients", "national_id", "TEXT NOT NULL DEFAULT ''"),
    ("patients", "birth_date", "TEXT NOT NULL DEFAULT ''"),
    ("appointments", "time", "TEXT NOT NULL DEFAULT '09:00'"),
    ("appointments", "status", "TEXT NOT NULL DEFAULT 'pending'"),
    ("appointments", "note", "TEXT NOT NULL DEFAULT ''"),
]


class Database:
    def __init__(self, path: str = ":memory:"):
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(SCHEMA)
        self._migrate()
        self.conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_appointments_doctor_date "
            "ON appointments (doctor_id, date)")
        self.conn.commit()

    def _migrate(self) -> None:
        for table, column, ddl in MIGRATIONS:
            existing = {r["name"] for r in self.conn.execute(f"PRAGMA table_info({table})")}
            if column not in existing:
                self.conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {ddl}")

    def close(self) -> None:
        self.conn.close()

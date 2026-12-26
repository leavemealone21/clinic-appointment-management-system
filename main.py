import sys
from ui import App
from notifiers import CompositeNotifier, ConsoleNotifier, FileNotifier
from repositories import (Database, SqliteAppointmentRepository,SqliteDoctorRepository, SqlitePatientRepository)
from services import (AppointmentService, DashboardService,DoctorService, PatientService)

def main():
    db = Database("clinic.db")
    doctor_repo = SqliteDoctorRepository(db)
    patient_repo = SqlitePatientRepository(db)
    appointment_repo = SqliteAppointmentRepository(db)
    notifier = CompositeNotifier([ConsoleNotifier(), FileNotifier("notifications.log")])
    doctors = DoctorService(doctor_repo, appointment_repo)
    patients = PatientService(patient_repo, appointment_repo)
    appointments = AppointmentService(appointment_repo, doctor_repo,patient_repo, notifier)
    dashboard = DashboardService(doctor_repo, patient_repo, appointment_repo)
    App(doctors, patients, appointments, dashboard).mainloop()


if __name__ == "__main__":
    main()

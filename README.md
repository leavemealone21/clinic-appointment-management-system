# Clinic Appointment Management System

A desktop application for managing doctors, patients, and clinic appointments. Built with Python, CustomTkinter, and SQLite, it separates the user interface, business rules, and data storage into distinct layers.

## Getting Started

From the project root, install the dependencies and launch the application:

```bash
python -m pip install -r requirements.txt
python main.py
```

On Debian or Ubuntu, if Tkinter is missing, install it with `sudo apt install python3-tk`.

## Features

- **Doctor and patient records:** Create, edit, search, and delete records. The application checks for duplicate medical registration numbers and national IDs and validates national ID check digits.
- **Appointment scheduling:** Book appointments during clinic hours, search and filter bookings, and change appointment statuses.
- **Booking rules:** A doctor cannot have two active appointments in the same time slot. Cancelling an appointment frees the slot without deleting the record. Doctors and patients with appointment records cannot be deleted.
- **Dashboard:** View doctor and patient counts, appointment statistics, and upcoming appointments.
- **Local notifications:** Booking and cancellation events are logged to the console and `notifications.log`. The application does not send SMS or email.
- **Appearance:** Switch between light and dark modes from the sidebar.

## Architecture

Domain models in `models/` represent and validate data. Services in `services/` enforce business rules, SQLite repositories in `repositories/` handle persistence, and `ui/` contains the CustomTkinter interface.

The design applies SOLID principles by separating responsibilities and making services depend on focused repository and notification interfaces. `main.py` serves as the composition root, connecting the concrete implementations to the user interface.

## Privacy

Do not publish `clinic.db` or `notifications.log`, as they may contain personal information. Use fictional records for demonstrations.

## Project Team

- [Sadaf Beigi](https://github.com/leavemealone21)
- [Elham Farshi]

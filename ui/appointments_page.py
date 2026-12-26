from datetime import date, time, timedelta
from tkinter import messagebox

import customtkinter as ctk

from config import time_slots
from models import AppointmentStatus
from services import AppointmentService, DoctorService, PatientService
from utils.text import normalize_digits, parse_iso_date
from .theme import (ACCENT, ACCENT_HOVER, BORDER, CARD, INPUT_BG, MUTED, TEXT, font)
from .widgets import (DataTable, labeled_combo, labeled_entry, make_button,
                      set_entry)

PLACEHOLDER = "انتخاب کنید..."
STATUS_FILTERS = {
    "همه": None,
    "در انتظار": AppointmentStatus.PENDING,
    "انجام‌شده": AppointmentStatus.DONE,
    "لغوشده": AppointmentStatus.CANCELLED,
}


class AppointmentsPage(ctk.CTkFrame):
    def __init__(self, master, appointments: AppointmentService,
                 doctors: DoctorService, patients: PatientService, notify):
        super().__init__(master, fg_color="transparent")
        self._appointments = appointments
        self._doctors = doctors
        self._patients = patients
        self._notify = notify
        self._doctor_ids: dict[str, int] = {}
        self._patient_ids: dict[str, int] = {}

        form = ctk.CTkFrame(self, width=340, fg_color=CARD, corner_radius=14,
                            border_width=1, border_color=BORDER)
        form.pack(side="right", fill="y", padx=(14, 0))
        form.pack_propagate(False)

        ctk.CTkLabel(form, text="ثبت نوبت جدید", font=font(17, "bold"),
                     text_color=TEXT, anchor="e").pack(fill="x", padx=20, pady=(20, 2))
        ctk.CTkLabel(form, text="پزشک و بیمار باید از قبل ثبت شده باشند.", font=font(11),
                     text_color=MUTED, anchor="e").pack(fill="x", padx=20)

        self._doctor_box = labeled_combo(form, "پزشک *")
        self._patient_box = labeled_combo(form, "بیمار *")
        self._date = labeled_entry(form, "تاریخ * (YYYY-MM-DD)", "2026-12-01")

        chips = ctk.CTkFrame(form, fg_color="transparent")
        chips.pack(fill="x", padx=20, pady=(6, 0))
        make_button(chips, "فردا", lambda: self._set_date(1), "secondary",
                    height=28, width=70, font=font(12)).pack(side="right")
        make_button(chips, "امروز", lambda: self._set_date(0), "secondary",
                    height=28, width=70, font=font(12)).pack(side="right", padx=(0, 6))

        ctk.CTkLabel(form, text="ساعت *", font=font(12), text_color=MUTED,
                     anchor="e").pack(fill="x", padx=20, pady=(12, 3))
        self._slots = [f"{t:%H:%M}" for t in time_slots()]
        self._time_box = ctk.CTkComboBox(
            form, values=self._slots, state="readonly", height=38, corner_radius=9,
            font=font(13), dropdown_font=font(13), fg_color=INPUT_BG,
            border_color=BORDER, text_color=TEXT)
        self._time_box.pack(fill="x", padx=20)

        self._note = labeled_entry(form, "توضیحات", "اختیاری؛ مثلاً کنترل دوره‌ای")

        make_button(form, "ثبت نوبت", self._book).pack(fill="x", padx=20, pady=(22, 6))
        self._reset_form()

        card = ctk.CTkFrame(self, fg_color=CARD, corner_radius=14,
                            border_width=1, border_color=BORDER)
        card.pack(side="left", fill="both", expand=True)

        toolbar = ctk.CTkFrame(card, fg_color="transparent")
        toolbar.pack(fill="x", padx=16, pady=(16, 8))
        self._search_box = ctk.CTkEntry(toolbar, placeholder_text="جستجو (پزشک، بیمار، تاریخ...)",
                                    width=250, height=38, corner_radius=9, justify="right",
                                    font=font(13), fg_color=INPUT_BG,
                                    border_color=BORDER, text_color=TEXT)
        self._search_box.pack(side="right")
        self._search_box.bind("<KeyRelease>", lambda e: self.refresh())

        self._status_filter = ctk.CTkSegmentedButton(
            toolbar, values=list(STATUS_FILTERS), command=lambda v: self.refresh(),
            selected_color=ACCENT, selected_hover_color=ACCENT_HOVER, font=font(12))
        self._status_filter.set("همه")
        self._status_filter.pack(side="right", padx=12)
        self._count_label = ctk.CTkLabel(toolbar, text="", font=font(12), text_color=MUTED)
        self._count_label.pack(side="left")

        self.table = DataTable(card, [
            ("id", "شناسه", 55), ("doctor", "پزشک", 150), ("patient", "بیمار", 150),
            ("date", "تاریخ", 100), ("time", "ساعت", 70),
            ("status", "وضعیت", 90), ("note", "توضیحات", 160)])
        self.table.pack(fill="both", expand=True, padx=16)

        bottom = ctk.CTkFrame(card, fg_color="transparent")
        bottom.pack(fill="x", padx=16, pady=14)
        make_button(bottom, "انجام شد", lambda: self._set_status(
            AppointmentStatus.DONE, "نوبت «انجام‌شده» علامت خورد."),
            "success", width=110).pack(side="right")
        make_button(bottom, "لغو نوبت", lambda: self._set_status(
            AppointmentStatus.CANCELLED, "نوبت لغو شد."),
            "warning", width=110).pack(side="right", padx=8)
        make_button(bottom, "حذف", self._delete, "danger", width=90).pack(side="right")

    def _set_date(self, days_from_today: int) -> None:
        set_entry(self._date, (date.today() + timedelta(days=days_from_today)).isoformat())

    def _reset_form(self) -> None:
        self._set_date(0)
        self._time_box.set(self._slots[0] if self._slots else "")
        set_entry(self._note, "")

    def _book(self) -> None:
        try:
            doctor_id = self._doctor_ids.get(self._doctor_box.get())
            patient_id = self._patient_ids.get(self._patient_box.get())
            if doctor_id is None or patient_id is None:
                raise ValueError("پزشک و بیمار را انتخاب کنید.")
            on_date = parse_iso_date(self._date.get())
            try:
                at_time = time.fromisoformat(normalize_digits(self._time_box.get()))
            except ValueError:
                raise ValueError("ساعت را از فهرست انتخاب کنید.") from None
            self._appointments.book(doctor_id, patient_id, on_date, at_time,
                                    self._note.get())
        except ValueError as e:
            messagebox.showerror("خطا", str(e))
            return
        set_entry(self._note, "")
        self.refresh()
        self._notify("نوبت با موفقیت ثبت شد.", "success")

    def _selected_id(self) -> int | None:
        row = self.table.selected_row()
        if row is None:
            messagebox.showwarning("توجه", "ابتدا یک نوبت را از جدول انتخاب کنید.")
            return None
        return int(row[0])

    def _set_status(self, status: AppointmentStatus, message: str) -> None:
        appointment_id = self._selected_id()
        if appointment_id is None:
            return
        try:
            self._appointments.set_status(appointment_id, status)
        except ValueError as e:
            messagebox.showerror("خطا", str(e))
            return
        self.refresh()
        self._notify(message, "success")

    def _delete(self) -> None:
        appointment_id = self._selected_id()
        if appointment_id is None:
            return
        if not messagebox.askyesno("تأیید حذف", "این نوبت برای همیشه حذف شود؟"):
            return
        try:
            self._appointments.delete(appointment_id)
        except ValueError as e:
            messagebox.showerror("خطا", str(e))
            return
        self.refresh()
        self._notify("نوبت حذف شد.", "success")

    def _refresh_choices(self) -> None:
        self._doctor_ids = {f"{d.id} - {d.describe()}": d.id for d in self._doctors.list_all()}
        self._patient_ids = {f"{p.id} - {p.name} ({p.phone})": p.id
                             for p in self._patients.list_all()}
        for box, ids in ((self._doctor_box, self._doctor_ids),
                         (self._patient_box, self._patient_ids)):
            current = box.get()
            box.configure(values=list(ids) or [PLACEHOLDER])
            box.set(current if current in ids else PLACEHOLDER)

    def refresh(self) -> None:
        self._refresh_choices()
        status = STATUS_FILTERS.get(self._status_filter.get())
        details = self._appointments.list_details(self._search_box.get(), status)
        self.table.set_rows(
            [(a.id, a.doctor_name, a.patient_name, a.date.isoformat(),
              f"{a.time:%H:%M}", a.status.label, a.note or "—") for a in details],
            [a.status.value for a in details])
        self._count_label.configure(text=f"{len(details)} نوبت")

    def restyle(self) -> None:
        self.table.restyle()

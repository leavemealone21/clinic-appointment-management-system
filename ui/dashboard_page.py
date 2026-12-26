import customtkinter as ctk
from services import AppointmentService, DashboardService
from .theme import (ACCENT, BORDER, CARD, INDIGO, MUTED, SKY, SUCCESS, TEXT, WARNING, font)
from .widgets import DataTable, StatCard, make_button

class DashboardPage(ctk.CTkFrame):
    def __init__(self, master, dashboard: DashboardService, appointments: AppointmentService, on_new_appointment):
        super().__init__(master, fg_color="transparent")
        self._dashboard = dashboard
        self._appointments = appointments

        cards = ctk.CTkFrame(self, fg_color="transparent")
        cards.pack(fill="x")
        definitions = [
            ("doctors", "پزشکان", ACCENT),
            ("patients", "بیماران", INDIGO),
            ("today", "نوبت‌های امروز", WARNING),
            ("upcoming", "نوبت‌های پیش‌رو", SKY),
            ("done", "ویزیت‌های انجام‌شده", SUCCESS),
        ]
        self._cards: dict[str, StatCard] = {}
        count = len(definitions)
        for i, (key, title, accent) in enumerate(definitions):
            column = count - 1 - i 
            cards.grid_columnconfigure(column, weight=1, uniform="cards")
            card = StatCard(cards, title, accent)
            card.grid(row=0, column=column, sticky="nsew",
                      padx=(0 if column == count - 1 else 7, 0 if column == 0 else 7))
            self._cards[key] = card

        panel = ctk.CTkFrame(self, fg_color=CARD, corner_radius=14,
                             border_width=1, border_color=BORDER)
        panel.pack(fill="both", expand=True, pady=(16, 0))

        head = ctk.CTkFrame(panel, fg_color="transparent")
        head.pack(fill="x", padx=18, pady=(16, 6))
        ctk.CTkLabel(head, text="نوبت‌های پیش‌رو", font=font(16, "bold"),
                     text_color=TEXT).pack(side="right")
        make_button(head, "ثبت نوبت جدید", on_new_appointment, width=140,
                    height=34).pack(side="left")

        self.table = DataTable(panel, [
            ("id", "شناسه", 60), ("doctor", "پزشک", 170), ("patient", "بیمار", 170),
            ("date", "تاریخ", 110), ("time", "ساعت", 80), ("note", "توضیحات", 200)],
            empty_text="نوبت پیش‌رویی وجود ندارد")
        self.table.pack(fill="both", expand=True, padx=18, pady=(0, 18))

    def refresh(self) -> None:
        stats = self._dashboard.stats()
        for key, card in self._cards.items():
            card.set_value(getattr(stats, key))
        upcoming = self._appointments.upcoming(limit=10)
        self.table.set_rows([
            (a.id, a.doctor_name, a.patient_name, a.date.isoformat(),
             f"{a.time:%H:%M}", a.note or "—") for a in upcoming])

    def restyle(self) -> None:
        self.table.restyle()

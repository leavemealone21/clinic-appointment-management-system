from datetime import date

import customtkinter as ctk

from config import APP_NAME, APP_VERSION
from services import (AppointmentService, DashboardService,
                      DoctorService, PatientService)
from .appointments_page import AppointmentsPage
from .dashboard_page import DashboardPage
from .entity_page import EntityPage, FieldSpec
from .theme import (ACCENT, BG, MUTED, SIDEBAR, SIDEBAR_HOVER, SIDEBAR_TEXT, TEXT,
                    apply_treeview_style, font)
from .widgets import EMPTY, show_toast

NAV_ITEMS = [
    ("dashboard", "داشبورد"),
    ("doctors", "پزشکان"),
    ("patients", "بیماران"),
    ("appointments", "نوبت‌ها"),
]


class App(ctk.CTk):
    def __init__(self, doctors: DoctorService, patients: PatientService,
                 appointments: AppointmentService, dashboard: DashboardService):
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        super().__init__(fg_color=BG)
        self.title(APP_NAME)
        self.geometry("1240x760")
        self.minsize(1080, 660)
        apply_treeview_style()

        self._nav_buttons: dict[str, ctk.CTkButton] = {}
        self._pages: dict[str, ctk.CTkFrame] = {}
        self._titles = dict(NAV_ITEMS)
        self._current_page: str | None = None

        self._build_sidebar()
        self._build_content(doctors, patients, appointments, dashboard)
        self.show_page("dashboard")

    def _build_sidebar(self) -> None:
        sidebar = ctk.CTkFrame(self, width=230, corner_radius=0, fg_color=SIDEBAR)
        sidebar.pack(side="right", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(sidebar, text="درمانگاه", font=font(26, "bold"),
                     text_color="white").pack(pady=(32, 0))
        ctk.CTkLabel(sidebar, text="سامانه مدیریت نوبت", font=font(12),
                     text_color=SIDEBAR_TEXT).pack(pady=(0, 28))

        for name, label in NAV_ITEMS:
            button = ctk.CTkButton(
                sidebar, text=label, anchor="e", height=46, corner_radius=10,
                fg_color="transparent", hover_color=SIDEBAR_HOVER,
                text_color=SIDEBAR_TEXT, font=font(14, "bold"),
                command=lambda n=name: self.show_page(n))
            button.pack(fill="x", padx=16, pady=4)
            self._nav_buttons[name] = button

        footer = ctk.CTkFrame(sidebar, fg_color="transparent")
        footer.pack(side="bottom", fill="x", pady=22)
        self._theme_switch = ctk.CTkSwitch(
            footer, text="حالت تیره", command=self._toggle_theme,
            text_color=SIDEBAR_TEXT, font=font(12), progress_color=ACCENT)
        self._theme_switch.pack(pady=(0, 10))
        ctk.CTkLabel(footer, text=f"نسخه {APP_VERSION}", font=font(11),
                     text_color=MUTED).pack()

    def _build_content(self, doctors, patients, appointments, dashboard) -> None:
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(side="left", fill="both", expand=True)

        header = ctk.CTkFrame(content, fg_color="transparent")
        header.pack(fill="x", padx=28, pady=(24, 14))
        self._page_title = ctk.CTkLabel(header, text="", font=font(26, "bold"), text_color=TEXT)
        self._page_title.pack(side="right")
        ctk.CTkLabel(header, text=f"امروز: {date.today().isoformat()}", font=font(13),
                     text_color=MUTED).pack(side="left")

        area = ctk.CTkFrame(content, fg_color="transparent")
        area.pack(fill="both", expand=True, padx=28, pady=(0, 24))

        def notify(text: str, kind: str = "success") -> None:
            show_toast(self, text, kind)

        self._pages["dashboard"] = DashboardPage(
            area, dashboard, appointments,
            on_new_appointment=lambda: self.show_page("appointments"))

        self._pages["doctors"] = EntityPage(
            area, noun="پزشک",
            fields=[
                FieldSpec("name", "نام و نام خانوادگی", "مثلاً علی رضایی", True),
                FieldSpec("specialty", "تخصص", "مثلاً قلب و عروق", True),
                FieldSpec("phone", "شماره تماس", "09121234567", True),
                FieldSpec("medical_code", "شماره نظام پزشکی", "اختیاری"),
            ],
            columns=[("id", "شناسه", 60), ("name", "نام", 170), ("specialty", "تخصص", 140),
                     ("phone", "شماره تماس", 120), ("medical_code", "نظام پزشکی", 110)],
            load_rows=lambda q: [
                (d.id, d.name, d.specialty, d.phone, d.medical_code or EMPTY)
                for d in doctors.search(q)],
            on_add=lambda v: doctors.register(
                v["name"], v["specialty"], v["phone"], v["medical_code"]),
            on_update=lambda i, v: doctors.update(
                i, v["name"], v["specialty"], v["phone"], v["medical_code"]),
            on_delete=doctors.delete, notify=notify)

        self._pages["patients"] = EntityPage(
            area, noun="بیمار",
            fields=[
                FieldSpec("name", "نام و نام خانوادگی", "مثلاً سارا احمدی", True),
                FieldSpec("phone", "شماره تماس", "09351234567", True),
                FieldSpec("national_id", "کد ملی", "۱۰ رقم؛ اختیاری"),
                FieldSpec("birth_date", "تاریخ تولد (YYYY-MM-DD)", "اختیاری"),
            ],
            columns=[("id", "شناسه", 60), ("name", "نام", 170), ("phone", "شماره تماس", 120),
                     ("national_id", "کد ملی", 110), ("birth_date", "تاریخ تولد", 100),
                     ("age", "سن", 50)],
            load_rows=lambda q: [
                (p.id, p.name, p.phone, p.national_id or EMPTY,
                 p.birth_date.isoformat() if p.birth_date else EMPTY,
                 p.age if p.age is not None else EMPTY)
                for p in patients.search(q)],
            on_add=lambda v: patients.register(
                v["name"], v["phone"], v["national_id"], v["birth_date"]),
            on_update=lambda i, v: patients.update(
                i, v["name"], v["phone"], v["national_id"], v["birth_date"]),
            on_delete=patients.delete, notify=notify)

        self._pages["appointments"] = AppointmentsPage(
            area, appointments, doctors, patients, notify)

    def show_page(self, name: str) -> None:
        for key, page in self._pages.items():
            page.pack_forget()
            self._nav_buttons[key].configure(
                fg_color=ACCENT if key == name else "transparent",
                text_color="white" if key == name else SIDEBAR_TEXT)
        page = self._pages[name]
        page.refresh()  
        page.pack(fill="both", expand=True)
        self._page_title.configure(text=self._titles[name])
        self._current_page = name

    def _toggle_theme(self) -> None:
        ctk.set_appearance_mode("dark" if self._theme_switch.get() else "light")
        apply_treeview_style()
        for page in self._pages.values():
            page.restyle()

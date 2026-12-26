import sys
from tkinter import ttk

import customtkinter as ctk

if sys.platform.startswith("win"):
    FONT_FAMILY = "Segoe UI"
elif sys.platform == "darwin":
    FONT_FAMILY = "Geeza Pro"
else:
    FONT_FAMILY = "DejaVu Sans"

BG = ("#F3F5F9", "#12151C")
CARD = ("#FFFFFF", "#1B1F2A")
STRIPE = ("#F8FAFC", "#202534")
INPUT_BG = ("#F8FAFC", "#232938")
BORDER = ("#E5E7EB", "#2A3040")
TEXT = ("#1F2937", "#E5E7EB")
MUTED = ("#6B7280", "#9CA3AF")

SIDEBAR = ("#14213D", "#0B0E14")
SIDEBAR_HOVER = ("#1F3159", "#1A2030")
SIDEBAR_TEXT = "#CBD5E1"

ACCENT = ("#0E9F9A", "#14B8A6")
ACCENT_HOVER = ("#0B817D", "#0F9488")
DANGER = ("#DC2626", "#EF4444")
DANGER_HOVER = ("#B91C1C", "#DC2626")
SUCCESS = ("#16A34A", "#22C55E")
SUCCESS_HOVER = ("#15803D", "#16A34A")
WARNING = ("#D97706", "#F59E0B")
WARNING_HOVER = ("#B45309", "#D97706")
INDIGO = ("#6366F1", "#818CF8")
SKY = ("#0EA5E9", "#38BDF8")

TREE_HEAD = ("#EEF2F7", "#262C3B")


def font(size: int = 13, weight: str = "normal") -> ctk.CTkFont:
    return ctk.CTkFont(family=FONT_FAMILY, size=size, weight=weight)


def pick(color):
    if isinstance(color, str):
        return color
    return color[1] if ctk.get_appearance_mode() == "Dark" else color[0]


def apply_treeview_style() -> None:
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Clinic.Treeview",
                    background=pick(CARD), fieldbackground=pick(CARD),
                    foreground=pick(TEXT), rowheight=36, borderwidth=0,
                    font=(FONT_FAMILY, 11))
    style.configure("Clinic.Treeview.Heading",
                    background=pick(TREE_HEAD), foreground=pick(TEXT),
                    relief="flat", borderwidth=0, padding=(8, 9),
                    font=(FONT_FAMILY, 11, "bold"))
    style.map("Clinic.Treeview",
              background=[("selected", pick(ACCENT))],
              foreground=[("selected", "#FFFFFF")])
    style.map("Clinic.Treeview.Heading",
              background=[("active", pick(TREE_HEAD))])
    style.layout("Clinic.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

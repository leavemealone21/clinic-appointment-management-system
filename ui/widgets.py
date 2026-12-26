import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from .theme import (ACCENT, ACCENT_HOVER, BORDER, CARD, DANGER, DANGER_HOVER,
                    INPUT_BG, MUTED, STRIPE, SUCCESS, SUCCESS_HOVER, TEXT,
                    WARNING, WARNING_HOVER, font, pick)

EMPTY = "—"
_BUTTON_STYLES = {
    "primary": dict(fg_color=ACCENT, hover_color=ACCENT_HOVER, text_color="white"),
    "success": dict(fg_color=SUCCESS, hover_color=SUCCESS_HOVER, text_color="white"),
    "warning": dict(fg_color=WARNING, hover_color=WARNING_HOVER, text_color="white"),
    "danger": dict(fg_color=DANGER, hover_color=DANGER_HOVER, text_color="white"),
    "secondary": dict(fg_color="transparent", hover_color=INPUT_BG,
                      text_color=TEXT, border_width=1, border_color=BORDER),
}

def make_button(master, text, command, kind="primary", **kwargs) -> ctk.CTkButton:
    options = dict(height=38, corner_radius=9, font=font(13, "bold"))
    options.update(_BUTTON_STYLES[kind])
    options.update(kwargs)
    return ctk.CTkButton(master, text=text, command=command, **options)


def labeled_entry(master, label: str, placeholder: str = "",
                  required: bool = False) -> ctk.CTkEntry:
    text = f"{label} *" if required else label
    ctk.CTkLabel(master, text=text, font=font(12), text_color=MUTED,
                 anchor="e").pack(fill="x", padx=20, pady=(12, 3))
    entry = ctk.CTkEntry(master, placeholder_text=placeholder, height=38,
                         corner_radius=9, justify="right", font=font(13),
                         fg_color=INPUT_BG, border_color=BORDER, text_color=TEXT)
    entry.pack(fill="x", padx=20)
    return entry


def labeled_combo(master, label: str) -> ctk.CTkComboBox:
    ctk.CTkLabel(master, text=label, font=font(12), text_color=MUTED,
                 anchor="e").pack(fill="x", padx=20, pady=(12, 3))
    combo = ctk.CTkComboBox(master, values=[""], state="readonly", height=38,
                            corner_radius=9, font=font(13), dropdown_font=font(13),
                            fg_color=INPUT_BG, border_color=BORDER, text_color=TEXT)
    combo.pack(fill="x", padx=20)
    return combo


def set_entry(entry: ctk.CTkEntry, value: str) -> None:
    entry.delete(0, "end")
    if value:
        entry.insert(0, value)


class DataTable(ctk.CTkFrame):
    def __init__(self, master, columns: list[tuple[str, str, int]],
                 empty_text: str = "موردی برای نمایش وجود ندارد"):
        super().__init__(master, fg_color="transparent")
        keys = [c[0] for c in columns]
        self.tree = ttk.Treeview(self, columns=keys,
                                 displaycolumns=list(reversed(keys)),
                                 show="headings", style="Clinic.Treeview",
                                 selectmode="browse")
        for key, heading, width in columns:
            self.tree.heading(key, text=heading)
            self.tree.column(key, width=width, minwidth=50, anchor="center")

        scroll = ctk.CTkScrollbar(self, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="left", fill="y")
        self.tree.pack(side="right", fill="both", expand=True)

        self._empty = ctk.CTkLabel(self, text=empty_text, font=font(13),
                                   text_color=MUTED, fg_color=CARD)
        self._rows: dict[str, tuple] = {}
        self.restyle()

    def restyle(self) -> None:
        self.tree.tag_configure("odd", background=pick(STRIPE))
        self.tree.tag_configure("even", background=pick(CARD))
        self.tree.tag_configure("pending", foreground=pick(TEXT))
        self.tree.tag_configure("done", foreground=pick(SUCCESS))
        self.tree.tag_configure("cancelled", foreground=pick(MUTED))

    def set_rows(self, rows: list[tuple], row_tags: list[str] | None = None) -> None:
        self.tree.delete(*self.tree.get_children())
        self._rows = {}
        for i, row in enumerate(rows):
            iid = str(row[0])
            self._rows[iid] = row
            tags = ["odd" if i % 2 else "even"]
            if row_tags and row_tags[i]:
                tags.append(row_tags[i])
            self.tree.insert("", "end", iid=iid, values=row, tags=tags)
        if rows:
            self._empty.place_forget()
        else:
            self._empty.place(relx=0.5, rely=0.5, anchor="center")

    def selected_row(self) -> tuple | None:
        selected = self.tree.selection()
        return self._rows.get(selected[0]) if selected else None

    def clear_selection(self) -> None:
        self.tree.selection_remove(self.tree.selection())

    def on_row_activate(self, callback) -> None:
        def handler(event):
            iid = self.tree.identify_row(event.y)
            if iid in self._rows:
                callback(self._rows[iid])
        self.tree.bind("<Double-1>", handler)


class StatCard(ctk.CTkFrame):
    def __init__(self, master, title: str, accent):
        super().__init__(master, fg_color=CARD, corner_radius=14,
                         border_width=1, border_color=BORDER)
        ctk.CTkFrame(self, height=5, corner_radius=3, fg_color=accent).pack(
            fill="x", padx=16, pady=(12, 0))
        self._value = ctk.CTkLabel(self, text="0", font=font(32, "bold"), text_color=TEXT)
        self._value.pack(pady=(10, 0))
        ctk.CTkLabel(self, text=title, font=font(12), text_color=MUTED).pack(pady=(0, 14))

    def set_value(self, value) -> None:
        self._value.configure(text=str(value))


_TOAST_COLORS = {"success": SUCCESS, "error": DANGER, "info": ACCENT}


def show_toast(root, text: str, kind: str = "success") -> None:
    frame = ctk.CTkFrame(root, fg_color=_TOAST_COLORS.get(kind, ACCENT), corner_radius=12)
    ctk.CTkLabel(frame, text=text, text_color="white",
                 font=font(13, "bold")).pack(padx=22, pady=11)
    frame.place(relx=0.5, rely=0.97, anchor="s")
    frame.lift()

    def remove():
        try:
            frame.destroy()
        except tk.TclError:
            pass

    root.after(2600, remove)

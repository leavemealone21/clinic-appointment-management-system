from dataclasses import dataclass
from tkinter import messagebox
import customtkinter as ctk
from .theme import BORDER, CARD, INPUT_BG, MUTED, TEXT, font
from .widgets import EMPTY, DataTable, labeled_entry, make_button, set_entry

@dataclass(frozen=True)
class FieldSpec:
    key: str
    label: str
    placeholder: str = ""
    required: bool = False

class EntityPage(ctk.CTkFrame):
    def __init__(self, master, *, noun: str, fields: list[FieldSpec],
                 columns: list[tuple[str, str, int]], load_rows,
                 on_add, on_update, on_delete, notify):
      
        super().__init__(master, fg_color="transparent")
        self._noun = noun
        self._field_specs = fields
        self._column_index = {key: i for i, (key, _, _) in enumerate(columns)}
        self._load_rows = load_rows
        self._on_add, self._on_update, self._on_delete = on_add, on_update, on_delete
        self._notify = notify
        self._editing_id: int | None = None
        self._field_entries: dict[str, ctk.CTkEntry] = {}

        form = ctk.CTkFrame(self, width=340, fg_color=CARD, corner_radius=14,border_width=1, border_color=BORDER)
        form.pack(side="right", fill="y", padx=(14, 0))
        form.pack_propagate(False)
        self._form_title = ctk.CTkLabel(form, text=f"ثبت {noun} جدید", font=font(17, "bold"),text_color=TEXT, anchor="e")
        self._form_title.pack(fill="x", padx=20, pady=(20, 2))
        ctk.CTkLabel(form, text="فیلدهای ستاره‌دار الزامی هستند.", font=font(11),text_color=MUTED, anchor="e").pack(fill="x", padx=20)
        for spec in fields:
            self._field_entries[spec.key] = labeled_entry(
                form, spec.label, spec.placeholder, spec.required)

        self._add_btn = make_button(form, "ثبت", self._add)
        self._add_btn.pack(fill="x", padx=20, pady=(22, 6))
        self._save_btn = make_button(form, "ذخیره‌ی تغییرات", self._save,
                                     "success", state="disabled")
        self._save_btn.pack(fill="x", padx=20, pady=6)
        make_button(form, "پاک‌کردن فرم", self._clear, "secondary").pack(
            fill="x", padx=20, pady=6)

        card = ctk.CTkFrame(self, fg_color=CARD, corner_radius=14,
                            border_width=1, border_color=BORDER)
        card.pack(side="left", fill="both", expand=True)

        toolbar = ctk.CTkFrame(card, fg_color="transparent")
        toolbar.pack(fill="x", padx=16, pady=(16, 8))
        self._search_box = ctk.CTkEntry(toolbar, placeholder_text="جستجو...", width=280,
                                    height=38, corner_radius=9, justify="right",
                                    font=font(13), fg_color=INPUT_BG,
                                    border_color=BORDER, text_color=TEXT)
        self._search_box.pack(side="right")
        self._search_box.bind("<KeyRelease>", lambda e: self.refresh())
        self._count_label = ctk.CTkLabel(toolbar, text="", font=font(12), text_color=MUTED)
        self._count_label.pack(side="left")

        self.table = DataTable(card, columns)
        self.table.pack(fill="both", expand=True, padx=16)
        self.table.on_row_activate(self._begin_edit)

        bottom = ctk.CTkFrame(card, fg_color="transparent")
        bottom.pack(fill="x", padx=16, pady=14)
        make_button(bottom, "حذف انتخاب‌شده", self._delete, "danger", width=150).pack(side="right")
        ctk.CTkLabel(bottom, text="برای ویرایش، روی یک ردیف دوبار کلیک کنید.",
                     font=font(12), text_color=MUTED).pack(side="left")

    def _form_values(self) -> dict[str, str]:
        return {key: entry.get() for key, entry in self._field_entries.items()}

    def _run(self, action) -> bool:
        try:
            action()
        except ValueError as e:
            messagebox.showerror("خطا", str(e))
            return False
        return True

    def _clear(self) -> None:
        for entry in self._field_entries.values():
            set_entry(entry, "")
        self._editing_id = None
        self._form_title.configure(text=f"ثبت {self._noun} جدید")
        self._add_btn.configure(state="normal")
        self._save_btn.configure(state="disabled")
        self.table.clear_selection()

    def _add(self) -> None:
        if self._run(lambda: self._on_add(self._form_values())):
            self._clear()
            self.refresh()
            self._notify(f"{self._noun} با موفقیت ثبت شد.", "success")

    def _begin_edit(self, row: tuple) -> None:
        self._editing_id = int(row[0])
        for spec in self._field_specs:
            value = str(row[self._column_index[spec.key]])
            set_entry(self._field_entries[spec.key], "" if value == EMPTY else value)
        self._form_title.configure(text=f"ویرایش {self._noun} (شناسه {row[0]})")
        self._add_btn.configure(state="disabled")
        self._save_btn.configure(state="normal")

    def _save(self) -> None:
        if self._editing_id is None:
            return
        if self._run(lambda: self._on_update(self._editing_id, self._form_values())):
            self._clear()
            self.refresh()
            self._notify("تغییرات ذخیره شد.", "success")

    def _delete(self) -> None:
        row = self.table.selected_row()
        if row is None:
            messagebox.showwarning("توجه", f"ابتدا یک {self._noun} را از جدول انتخاب کنید.")
            return
        if not messagebox.askyesno("تأیید حذف", f"{self._noun} انتخاب‌شده حذف شود؟"):
            return
        item_id = int(row[0])
        if self._run(lambda: self._on_delete(item_id)):
            if self._editing_id == item_id:
                self._clear()
            self.refresh()
            self._notify(f"{self._noun} حذف شد.", "success")

    def refresh(self) -> None:
        rows = self._load_rows(self._search_box.get())
        self.table.set_rows(rows)
        self._count_label.configure(text=f"{len(rows)} مورد")

    def restyle(self) -> None:
        self.table.restyle()

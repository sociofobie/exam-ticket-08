import sqlite3
import tkinter as tk
from datetime import date, datetime
from pathlib import Path
from tkinter import messagebox, ttk


DATABASE = Path(__file__).with_name("students.sqlite3")
FIELDS = ("Фамилия", "Имя", "Отчество", "Дата рождения", "Номер группы")
BIRTHDAY_FORMAT = "ДД.ММ.ГГГГ"


def format_birthday(day):
    return f"{day.day:02d}.{day.month:02d}.{day.year:04d}"


def save_student(db, values):
    surname, name, patronymic, birthday, group = (value.strip() for value in values)
    if not surname or not name or not group:
        raise ValueError("Введите фамилию, имя и номер группы.")

    try:
        day = datetime.strptime(birthday, "%d.%m.%Y").date()
        if day > date.today() or format_birthday(day) != birthday:
            raise ValueError
    except ValueError:
        raise ValueError(f"Введите дату в формате {BIRTHDAY_FORMAT}, не позднее сегодняшней.") from None

    with db:
        db.execute(
            """INSERT INTO students (surname, name, patronymic, birthday, group_no)
               VALUES (?, ?, ?, ?, ?)""",
            (surname, name, patronymic, day.isoformat(), group),
        )


def main():
    db = sqlite3.connect(DATABASE)
    try:
        with db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY,
                    surname TEXT NOT NULL,
                    name TEXT NOT NULL,
                    patronymic TEXT,
                    birthday TEXT NOT NULL,
                    group_no TEXT NOT NULL
                )
            """)

        window = tk.Tk()
        window.title("Карточка студента")
        form = ttk.Frame(window, padding=16)
        form.pack(fill="both", expand=True)
        form.columnconfigure(1, weight=1)
        entries = []

        for row, label in enumerate(FIELDS):
            ttk.Label(form, text=label).grid(row=row, column=0, sticky="w", padx=(0, 16))
            entry = ttk.Entry(form, width=34 if row < 3 else 22)
            entry.grid(row=row, column=1, sticky="ew" if row < 3 else "w", pady=4)
            entries.append(entry)

        ttk.Label(form, text=BIRTHDAY_FORMAT).grid(row=3, column=2, sticky="w", padx=(8, 0))

        def submit():
            try:
                save_student(db, [entry.get() for entry in entries])
            except (ValueError, sqlite3.Error) as error:
                messagebox.showerror("Ввод", str(error), parent=window)
                return

            for entry in entries:
                entry.delete(0, tk.END)
            messagebox.showinfo("Ввод", "Запись сохранена.", parent=window)
            entries[0].focus_set()

        buttons = ttk.Frame(form)
        buttons.grid(row=len(FIELDS), column=0, columnspan=3, pady=(14, 0))
        ttk.Button(buttons, text="Ввод", command=submit).pack(side="left", padx=4)
        ttk.Button(buttons, text="Выход", command=window.destroy).pack(side="left", padx=4)
        entries[0].focus_set()
        window.mainloop()

        print(" | ".join(FIELDS))
        for surname, name, patronymic, birthday, group in db.execute(
            """SELECT surname, name, COALESCE(patronymic, ''), birthday, group_no
               FROM students ORDER BY id"""
        ):
            display_birthday = format_birthday(date.fromisoformat(birthday))
            print(" | ".join((surname, name, patronymic, display_birthday, group)))
    finally:
        db.close()


if __name__ == "__main__":
    main()

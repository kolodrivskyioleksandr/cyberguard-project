import os
import random
import tkinter as tk
from tkinter import messagebox, ttk, filedialog

# графік
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


# перевірка на складність
def check_password_strength(password):
    if len(password) < 6:
        return "Слабкий"

    score = 0
    if len(password) >= 10:
        score += 1
    if any(c.isdigit() for c in password):
        score += 1
    if any(c.isupper() for c in password):
        score += 1
    if any(c in "!@#$%^&*()_+" for c in password):
        score += 1

    if score >= 3:
        return "Надійний"
    elif score == 2:
        return "Середній"
    else:
        return "Слабкий"


class PasswordCheckerApp:

    def __init__(self, root_window):
        self.window = root_window
        self.window.title("CyberGuard v2.5 — Аналізатор Безпеки БД Абонентів")
        self.window.geometry("1250x780")
        self.window.configure(bg="#0f172a")  # Темний фон (Slate 900)

        self.database = []
        self.id_counter = 0


        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.style.configure(
            "Treeview",
            background="#1e293b",
            fieldbackground="#1e293b",
            foreground="#f8fafc",
            rowheight=38,
            font=("Segoe UI", 10),
            borderwidth=0,
        )
        self.style.configure(
            "Treeview.Heading",
            background="#334155",
            foreground="#38bdf8",
            font=("Segoe UI", 11, "bold"),
            padding=8,
        )
        self.style.map("Treeview", background=[("selected", "#2563eb")])

        self.create_interface()
        self.add_demo_users()
        self.refresh_all()

    def create_interface(self):

        top_panel = tk.Frame(self.window, bg="#1e293b", bd=0)
        top_panel.pack(fill="x", ipady=5)

        title = tk.Label(
            top_panel,
            text="⚡ CyberGuard",
            bg="#1e293b",
            fg="#38bdf8",
            font=("Segoe UI", 16, "bold"),
        )
        title.pack(side="left", padx=25, pady=15)


        header_buttons = tk.Frame(top_panel, bg="#1e293b")
        header_buttons.pack(side="right", padx=25, pady=12)


        import_btn = tk.Button(
            header_buttons,
            text="📂 Завантажити TXT",
            bg="#f59e0b",  # Помаранчевий
            fg="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=8,
            cursor="hand2",
            command=self.import_from_txt,
        )
        import_btn.pack(side="left", padx=5)


        export_btn = tk.Button(
            header_buttons,
            text="💾 Вивантажити TXT",
            bg="#3b82f6",  # Синій
            fg="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=8,
            cursor="hand2",
            command=self.export_to_txt,
        )
        export_btn.pack(side="left", padx=5)


        add_button = tk.Button(
            header_buttons,
            text="➕ Додати вручну",
            bg="#10b981",  # Зелений
            fg="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=15,
            pady=8,
            cursor="hand2",
            command=self.open_add_window,
        )
        add_button.pack(side="left", padx=5)

        # Панелька в якій пошук і фільтри
        toolbar = tk.Frame(self.window, bg="#1e293b", padx=20, pady=12)
        toolbar.pack(fill="x", padx=25, pady=(20, 10))

        tk.Label(
            toolbar,
            text="🔍 Пошук:",
            bg="#1e293b",
            fg="#94a3b8",
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left", padx=(0, 5))

        self.search_entry = tk.Entry(
            toolbar,
            font=("Segoe UI", 10),
            width=28,
            bg="#334155",
            fg="white",
            insertbackground="white",
            relief="flat",
            bd=6,
        )
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind("<KeyRelease>", lambda event: self.refresh_all())

        tk.Label(
            toolbar,
            text="↕ Сортувати:",
            bg="#1e293b",
            fg="#94a3b8",
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left", padx=(25, 5))

        self.sort_combobox = ttk.Combobox(
            toolbar, values=["Спочатку старі", "Спочатку нові"], state="readonly"
        )
        self.sort_combobox.current(0)
        self.sort_combobox.pack(side="left", padx=5)
        self.sort_combobox.bind(
            "<<ComboboxSelected>>", lambda event: self.refresh_all()
        )


        report_button = tk.Button(
            toolbar,
            text="📊 Сформувати аналітичний звіт",
            bg="#6366f1",
            fg="white",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=5,
            cursor="hand2",
            command=self.export_analytics_report,
        )
        report_button.pack(side="right", padx=5)


        delete_button = tk.Button(
            toolbar,
            text="🗑 Видалити",
            bg="#ef4444",
            fg="white",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=5,
            cursor="hand2",
            command=self.delete_selected_user,
        )
        delete_button.pack(side="right", padx=5)

        # данні
        main_container = tk.Frame(self.window, bg="#0f172a")
        main_container.pack(fill="both", expand=True, padx=25, pady=10)

        # Ліва сторона таблиці
        table_container = tk.Frame(main_container, bg="#1e293b")
        table_container.pack(
            side="left", fill="both", expand=True, padx=(0, 15), pady=5
        )

        columns = ("name", "phone", "password", "status")
        self.table = ttk.Treeview(
            table_container, columns=columns, show="headings"
        )

        self.table.heading("name", text="Прізвище та Ім'я абонента")
        self.table.heading("phone", text="Номер телефону")
        self.table.heading("password", text="Пароль")
        self.table.heading("status", text="Рівень кібербезпеки")

        self.table.column("name", width=260, anchor="w")
        self.table.column("phone", width=140, anchor="center")
        self.table.column("password", width=140, anchor="center")
        self.table.column("status", width=130, anchor="center")

        self.table.tag_configure("Слабкий", foreground="#f87171")
        self.table.tag_configure("Середній", foreground="#fbbf24")
        self.table.tag_configure("Надійний", foreground="#34d399")

        self.table.pack(fill="both", expand=True, padx=2, pady=2)

        # Графік і тд, права сторона
        self.chart_frame = tk.LabelFrame(
            main_container,
            text=" 📊 Графічна аналітика систем ",
            bg="#1e293b",
            font=("Segoe UI", 11, "bold"),
            fg="#f8fafc",
            padx=15,
            pady=15,
            width=420,
            bd=0,
        )
        self.chart_frame.pack(side="right", fill="both", expand=False, pady=5)
        self.chart_frame.pack_propagate(False)

        self.status_indicator = tk.Label(
            self.chart_frame,
            text="Оцінка бази...",
            font=("Segoe UI", 12, "bold"),
            bg="#1e293b",
            pady=5,
        )
        self.status_indicator.pack(fill="x", pady=(0, 10))

        self.chart_canvas = None

    def refresh_all(self):
        for row in self.table.get_children():
            self.table.delete(row)

        search_query = self.search_entry.get().strip().lower()

        display_list = []
        for user in self.database:
            if (
                search_query in user["name"].lower()
                or search_query in user["phone"].lower()
            ):
                display_list.append(user)

        sort_type = self.sort_combobox.get()
        if sort_type == "Спочатку нові":
            display_list.sort(key=lambda x: x["id"], reverse=True)
        else:
            display_list.sort(key=lambda x: x["id"])

        stats = {"Слабкий": 0, "Середній": 0, "Надійний": 0}

        for user in display_list:
            strength = check_password_strength(user["password"])
            stats[strength] += 1

            self.table.insert(
                "",
                "end",
                iid=str(user["id"]),
                values=(user["name"], user["phone"], user["password"], strength),
                tags=(strength,),
            )

        if len(display_list) == 0:
            self.status_indicator.configure(text="БД порожня 📂", fg="#94a3b8")
        elif stats["Слабкий"] > (len(display_list) / 3):
            self.status_indicator.configure(
                text="⚠️ КРИТИЧНО: Багато слабких паролів!", fg="#ef4444"
            )
        else:
            self.status_indicator.configure(
                text="✅ СТАБІЛЬНО: База захищена", fg="#10b981"
            )

        self.draw_chart(stats)

    def draw_chart(self, stats_data):
        if self.chart_canvas:
            self.chart_canvas.get_tk_widget().destroy()

        fig = Figure(figsize=(4, 4.5), dpi=100, facecolor="#1e293b")
        ax = fig.add_subplot(111, facecolor="#1e293b")

        categories = list(stats_data.keys())
        values = list(stats_data.values())
        colors = ["#ef4444", "#fbbf24", "#10b981"]

        ax.bar(categories, values, color=colors, width=0.5)

        ax.set_title(
            "Статистика категорій паролів",
            fontsize=11,
            fontweight="bold",
            color="#f8fafc",
            pad=12,
        )
        ax.set_ylabel("Кількість", fontsize=9, color="#94a3b8")

        ax.tick_params(colors="#94a3b8", labelsize=9)
        ax.xaxis.label.set_color("#94a3b8")
        ax.yaxis.label.set_color("#94a3b8")

        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#475569")
        ax.spines["bottom"].set_color("#475569")

        ax.grid(axis="y", linestyle=":", alpha=0.3, color="#ffffff")

        max_val = max(values) if values else 0
        ax.set_yticks(range(0, max_val + 2))

        self.chart_canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        self.chart_canvas.draw()
        self.chart_canvas.get_tk_widget().pack(fill="both", expand=True)

    # Загрузити ТХТ
    def import_from_txt(self):
        file_path = filedialog.askopenfilename(
            title="Оберіть файл бази абонентів",
            filetypes=[("Текстові файли", "*.txt"), ("Усі файли", "*.*")],
        )
        if not file_path:
            return

        try:
            loaded_count = 0
            with open(file_path, "r", encoding="utf-8") as file:
                for line in file:
                    line = line.strip()
                    if not line or ":" not in line:
                        continue

                    # !ФОРМАТ МАЄ БУТИ ТАКИМ, ПОВІДОМИТИ ЮЗЕРА ПРОГИ! ПІБ:Телефон:Пароль
                    parts = line.split(":")
                    if len(parts) >= 3:
                        name = parts[0].strip()
                        phone = parts[1].strip()
                        password = parts[2].strip()

                        self.database.append(
                            {
                                "id": self.id_counter,
                                "name": name,
                                "phone": phone,
                                "password": password,
                            }
                        )
                        self.id_counter += 1
                        loaded_count += 1

            self.refresh_all()
            messagebox.showinfo(
                "Успіх",
                f"Імпорт завершено!\nУспішно завантажено {loaded_count} абонентів.",
            )

        except Exception as e:
            messagebox.showerror(
                "Помилка", f"Не вдалося зчитати файл.\nОпис помилки: {e}"
            )

    # Збереження таблиці
    def export_to_txt(self):
        if not self.database:
            messagebox.showwarning(
                "Експорт", "База порожня. Немає даних для збереження!"
            )
            return

        file_path = filedialog.asksaveasfilename(
            title="Зберегти базу як...",
            defaultextension=".txt",
            filetypes=[("Текстові файли", "*.txt")],
        )
        if not file_path:
            return

        try:
            with open(file_path, "w", encoding="utf-8") as file:
                for user in self.database:
                    file.write(
                        f"{user['name']}:{user['phone']}:{user['password']}\n"
                    )

            messagebox.showinfo(
                "Успіх", f"Базу даних успішно вивантажено у файл:\n{file_path}"
            )
        except Exception as e:
            messagebox.showerror(
                "Помилка", f"Не вдалося зберегти файл.\nОпис помилки: {e}"
            )

    def open_add_window(self):
        popup = tk.Toplevel(self.window)
        popup.title("Реєстрація картки абонента")
        popup.geometry("380x440")
        popup.resizable(False, False)
        popup.configure(padx=25, pady=20, bg="#1e293b")
        popup.grab_set()

        def validate_name(text_inserted):
            if text_inserted == "":
                return True
            return all(c.isalpha() or c in " .'" for c in text_inserted)

        def validate_phone(text_inserted):
            if text_inserted == "":
                return True
            for index, char in enumerate(text_inserted):
                if index == 0 and char == "+":
                    continue
                if not char.isdigit():
                    return False
            return True

        reg_name = popup.register(validate_name)
        reg_phone = popup.register(validate_phone)

        tk.Label(
            popup,
            text="Прізвище та Ім'я:",
            bg="#1e293b",
            fg="#94a3b8",
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", pady=(5, 2))
        input_name = tk.Entry(
            popup,
            font=("Segoe UI", 10),
            width=38,
            bg="#334155",
            fg="white",
            relief="flat",
            bd=6,
            insertbackground="white",
        )
        input_name.pack()
        input_name.configure(validate="key", validatecommand=(reg_name, "%P"))

        tk.Label(
            popup,
            text="Номер телефону:",
            bg="#1e293b",
            fg="#94a3b8",
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", pady=(12, 2))
        input_phone = tk.Entry(
            popup,
            font=("Segoe UI", 10),
            width=38,
            bg="#334155",
            fg="white",
            relief="flat",
            bd=6,
            insertbackground="white",
        )
        input_phone.insert(0, "+380")
        input_phone.pack()
        input_phone.configure(validate="key", validatecommand=(reg_phone, "%P"))

        tk.Label(
            popup,
            text="Пароль абонента:",
            bg="#1e293b",
            fg="#94a3b8",
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", pady=(12, 2))

        pass_frame = tk.Frame(popup, bg="#1e293b")
        pass_frame.pack(fill="x")

        input_pass = tk.Entry(
            pass_frame,
            font=("Segoe UI", 10),
            width=26,
            bg="#334155",
            fg="white",
            relief="flat",
            bd=6,
            insertbackground="white",
        )
        input_pass.pack(side="left")

        def generate_secure_password():
            chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890!@#$%"
            new_pass = "".join(random.choice(chars) for _ in range(12))
            input_pass.delete(0, tk.END)
            input_pass.insert(0, new_pass)

        gen_btn = tk.Button(
            pass_frame,
            text="🎲 Згенерувати",
            bg="#3b82f6",
            fg="white",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            command=generate_secure_password,
            cursor="hand2",
        )
        gen_btn.pack(side="right", padx=(5, 0))

        def save_data():
            name = input_name.get().strip()
            phone = input_phone.get().strip()
            password = input_pass.get().strip()

            if not name or not phone or not password:
                messagebox.showwarning("Помилка", "Будь ласка, заповніть всі поля!")
                return

            self.database.append(
                {
                    "id": self.id_counter,
                    "name": name,
                    "phone": phone,
                    "password": password,
                }
            )
            self.id_counter += 1

            self.refresh_all()
            popup.destroy()
            messagebox.showinfo("Успіх", f"Абонента {name} додано.")

        save_btn = tk.Button(
            popup,
            text="💾 Зберегти дані",
            bg="#10b981",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            command=save_data,
            relief="flat",
            pady=8,
            cursor="hand2",
        )
        save_btn.pack(pady=35, fill="x")

    def delete_selected_user(self):
        selected_item = self.table.selection()

        if not selected_item:
            messagebox.showwarning("Увага", "Виберіть абонента для видалення!")
            return

        confirm = messagebox.askyesno("Підтвердження", "Видалити абонента?")
        if confirm:
            user_id = int(selected_item[0])
            self.database = [user for user in self.database if user["id"] != user_id]
            self.refresh_all()
            messagebox.showinfo("Успіх", "Запис видалено.")

    def export_analytics_report(self):
        if not self.database:
            messagebox.showwarning("Експорт", "Немає даних для створення звіту.")
            return

        weak_count = 0
        medium_count = 0
        strong_count = 0

        for u in self.database:
            st = check_password_strength(u["password"])
            if st == "Слабкий":
                weak_count += 1
            elif st == "Середній":
                medium_count += 1
            else:
                strong_count += 1

        total = len(self.database)
        weak_percent = (weak_count / total) * 100

        try:
            with open("security_report.txt", "w", encoding="utf-8") as report_file:
                report_file.write(
                    "==================================================\n"
                )
                report_file.write(
                    "         ЗВІТ ПРО СТАН БЕЗПЕКИ ПАРОЛІВ БД        \n"
                )
                report_file.write(
                    "==================================================\n\n"
                )
                report_file.write(f"Всього абонентів у базі: {total}\n")
                report_file.write(f" - Надійні паролі: {strong_count} записів\n")
                report_file.write(f" - Середній рівень: {medium_count}\n")
                report_file.write(f" - КРИТИЧНО СЛАБКІ: {weak_count}\n\n")
                report_file.write(
                    f"Відсоток потенційно вразливих користувачів: {weak_percent:.1f}%\n\n"
                )
                report_file.write("РЕКОМЕНДАЦІЇ АДМІНІСТРАТОРУ:\n")
                if weak_percent > 30:
                    report_file.write(
                        "-> ТЕРМІНОВО: Змусити користувачів оновити паролі через генератор.\n"
                    )
                else:
                    report_file.write(
                        "-> Стан бази відповідає базовим нормам кібербезпеки.\n"
                    )

            messagebox.showinfo(
                "Успіх",
                "Звіт успішно збережено у файл 'security_report.txt'!",
            )
        except Exception as error:
            messagebox.showerror(
                "Помилка", f"Не вдалося зберегти звіт. Помилка: {error}"
            )

    def add_demo_users(self):
        demo_data = [
            ("Мартиненко О.В.", "+380501112233", "12345"),
            ("Клименко Д.М.", "+380674445566", "Password_2026"),
            ("Антонюк А.І.", "+380937778899", "qwerty"),
            ("Ткаченко С.П.", "+380950001122", "Admin#9911"),
            ("Ковальчук Р.О.", "+380663334455", "super_user"),
        ]
        for name, phone, password in demo_data:
            self.database.append(
                {
                    "id": self.id_counter,
                    "name": name,
                    "phone": phone,
                    "password": password,
                }
            )
            self.id_counter += 1


if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordCheckerApp(root)
    root.mainloop()
import sqlite3

import arabic_reshaper
import customtkinter as ctk
import matplotlib.pyplot as plt
from bidi.algorithm import get_display
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class CoursesDashboard(ctk.CTkFrame):
    def __init__(self, parent, controller, back_command):
        super().__init__(parent, fg_color=("white", "#001239"))

        self.selected_year = ctk.StringVar(value="الكل")
        self.controller = controller
        self.back_command = back_command

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.render_dashboard()

    def fix_arabic(self, text):
        reshaped_text = arabic_reshaper.reshape(text)
        return get_display(reshaped_text)

    def render_dashboard(self):
        for widget in self.winfo_children():
            widget.destroy()

        try:
            conn = sqlite3.connect("data.db")
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT substr([تاريخ بدأ الدورة],1,4) FROM trainees")
            years = sorted([y[0] for y in cursor.fetchall() if y[0]])
            years.insert(0, "الكل")

            top_bar = ctk.CTkFrame(self, fg_color="transparent")
            top_bar.pack(fill="x", pady=(5, 2), padx=20)

            top_bar.grid_columnconfigure(0, weight=1)
            top_bar.grid_columnconfigure(1, weight=0)
            top_bar.grid_columnconfigure(2, weight=0)

            ctk.CTkLabel(
                top_bar,
                text=self.fix_arabic("اختر السنة:"),
                font=("Segoe UI", 14),
                text_color="white",
            ).grid(row=0, column=2, sticky="e", padx=5)

            year_menu = ctk.CTkOptionMenu(
                top_bar,
                values=years,
                variable=self.selected_year,
                command=lambda _: self.render_dashboard(),
                width=120,
            )
            year_menu.grid(row=0, column=1, padx=5)

            mini_card = ctk.CTkFrame(
                top_bar,
                fg_color="#301168",
                corner_radius=12,
                height=45,
            )
            mini_card.grid(row=0, column=0, sticky="w", padx=(0, 20))

            mini_card.grid_propagate(False)
            mini_card.grid_columnconfigure(0, weight=0)
            mini_card.grid_columnconfigure(1, weight=1)

            if self.selected_year.get() == "الكل":
                cursor.execute(
                    """
                    SELECT [اسم الدورة], [نوع الدورة], [مكان الدورة], [جدولة الدورة]
                    FROM trainees
                    GROUP BY [اسم الدورة], [رمز الدورة], [تاريخ بدأ الدورة]
                """
                )
            else:
                cursor.execute(
                    """
                    SELECT [اسم الدورة], [نوع الدورة], [مكان الدورة], [جدولة الدورة]
                    FROM trainees
                    WHERE substr([تاريخ بدأ الدورة],1,4) = ?
                    GROUP BY [اسم الدورة], [رمز الدورة], [تاريخ بدأ الدورة]
                """,
                    (self.selected_year.get(),),
                )

            courses = cursor.fetchall()
            total_c = len(courses)
            stats = {
                "types": {"تطويرية": 0, "حتمية": 0, "اساسية": 0},
                "sched": {"مبرمجة": 0, "غير مبرمجة": 0},
                "locs": {"الصنوف": 0, "الاساس": 0, "الخاص": 0},
            }

            for c in courses:
                for k in stats["types"]:
                    if k in str(c[1]):
                        stats["types"][k] += 1
                if "غير مبرمجة" in str(c[3]):
                    stats["sched"]["غير مبرمجة"] += 1
                elif "مبرمجة" in str(c[3]):
                    stats["sched"]["مبرمجة"] += 1

                t_loc = str(c[2])
                if "صنوف" in t_loc:
                    stats["locs"]["الصنوف"] += 1
                elif "اساس" in t_loc:
                    stats["locs"]["الاساس"] += 1
                elif "خاص" in t_loc:
                    stats["locs"]["الخاص"] += 1

            conn.close()

            ctk.CTkLabel(
                mini_card,
                text=str(total_c),
                font=("Segoe UI", 20, "bold"),
                text_color="#00ffff",
            ).grid(row=0, column=0, padx=15)

            ctk.CTkLabel(
                mini_card,
                text=self.fix_arabic("إجمالي الدورات"),
                font=("Segoe UI", 13),
                text_color="white",
            ).grid(row=0, column=1, padx=10)

            chart_container = ctk.CTkFrame(self, fg_color="transparent")
            chart_container.pack(fill="x", pady=2)
            chart_container.grid_columnconfigure((0, 1, 2), weight=1)

            self.create_chart(
                chart_container,
                0,
                2,
                "حسب النوع",
                stats["types"].keys(),
                stats["types"].values(),
                "#F1C40F",
                "bar",
            )
            self.create_chart(
                chart_container,
                0,
                1,
                "حسب الجدولة",
                stats["sched"].keys(),
                stats["sched"].values(),
                ["#802BA4", "#F1C40F"],
                "pie",
            )
            self.create_chart(
                chart_container,
                0,
                0,
                "حسب المكان",
                stats["locs"].keys(),
                stats["locs"].values(),
                "#F1C40F",
                "bar",
            )

            self.create_timeline_chart(self)
        except Exception as e:
            ctk.CTkLabel(self, text=f"Error: {e}").pack()

    def create_chart(self, master, row, col, title, labels, values, color, chart_type):
        frame = ctk.CTkFrame(master, fg_color="#0A1F4D", corner_radius=10)
        frame.grid(row=row, column=col, padx=10, sticky="nsew")

        fig, ax = plt.subplots(figsize=(4, 3), dpi=85)
        fig.patch.set_facecolor("#0A1F4D")
        ax.set_facecolor("#0A1F4D")

        fixed_labels = [self.fix_arabic(label) for label in labels]
        vals = list(values)

        if chart_type == "bar":
            bars = ax.bar(fixed_labels, vals, color=color)
            ax.bar_label(bars, padding=3, color="white", fontsize=9, weight="bold")
        elif chart_type == "barh":
            bars = ax.barh(fixed_labels, vals, color=color)
            ax.bar_label(bars, padding=3, color="white", fontsize=9, weight="bold")
        elif chart_type == "pie":
            if sum(vals) == 0:
                ax.text(0.5, 0.5, "لا توجد بيانات", ha="center", va="center", color="white", fontsize=12)
                ax.set_xticks([])
                ax.set_yticks([])
            else:
                ax.pie(
                    vals,
                    labels=fixed_labels,
                    autopct=lambda p: "{:.0f}".format(p * sum(vals) / 100),
                    textprops={"color": "w", "fontsize": 9},
                    colors=color,
                    startangle=140,
                )

        ax.set_title(self.fix_arabic(title), color="white", fontsize=11, pad=10)
        ax.tick_params(colors="white", labelsize=8)
        for spine in ax.spines.values():
            spine.set_visible(False)

        canvas = FigureCanvasTkAgg(fig, master=frame)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=5)
        plt.close(fig)

    def create_timeline_chart(self, master):
        container = ctk.CTkFrame(master, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=20, pady=(5, 15))

        master.pack_propagate(False)
        container.grid_columnconfigure(0, weight=3)
        container.grid_columnconfigure(1, weight=1)

        chart_frame = ctk.CTkFrame(container, fg_color="#0A1F4D", corner_radius=15)
        chart_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        conn = sqlite3.connect("data.db")
        cursor = conn.cursor()

        if self.selected_year.get() == "الكل":
            cursor.execute(
                """
                SELECT [تاريخ بدأ الدورة]
                FROM trainees
                GROUP BY [اسم الدورة], [رمز الدورة], [تاريخ بدأ الدورة]
            """
            )
        else:
            cursor.execute(
                """
                SELECT [تاريخ بدأ الدورة]
                FROM trainees
                WHERE substr([تاريخ بدأ الدورة],1,4) = ?
                GROUP BY [اسم الدورة], [رمز الدورة], [تاريخ بدأ الدورة]
            """,
                (self.selected_year.get(),),
            )

        dates = cursor.fetchall()

        monthly_counts = [0] * 12
        for d in dates:
            try:
                month = int(str(d[0]).split("-")[1])
                if 1 <= month <= 12:
                    monthly_counts[month - 1] += 1
            except (ValueError, IndexError):
                continue

        fig, ax = plt.subplots(figsize=(8, 2.5), dpi=100)
        fig.patch.set_facecolor("#0A1F4D")
        ax.set_facecolor("#0A1F4D")

        months = [self.fix_arabic(str(i)) for i in range(1, 13)]
        ax.plot(months, monthly_counts, marker="o", color="#00ffff", linewidth=2, markersize=6, zorder=3)
        ax.plot(months, monthly_counts, color="#00ffff", linewidth=6, alpha=0.15, zorder=2)

        for i, value in enumerate(monthly_counts):
            if value > 0:
                ax.text(i, value + 0.1, str(value), color="white", ha="center", fontsize=9, weight="bold")

        ax.tick_params(colors="white", labelsize=8)
        ax.set_title(self.fix_arabic("توزيع الدورات على مدار أشهر السنة"), color="#00ffff", fontsize=12)
        ax.grid(True, linestyle="--", alpha=0.05, color="white")

        for spine in ax.spines.values():
            spine.set_visible(False)

        canvas = FigureCanvasTkAgg(fig, master=chart_frame)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=5)
        plt.close(fig)

        table_frame = ctk.CTkFrame(container, fg_color="#0A1F4D", corner_radius=15)
        table_frame.grid(row=0, column=1, sticky="nsew")

        ctk.CTkLabel(
            table_frame,
            text=self.fix_arabic("أعلى 10 دورات"),
            font=("Segoe UI", 14, "bold"),
            text_color="#00ffff",
        ).pack(pady=8)

        if self.selected_year.get() == "الكل":
            cursor.execute(
                """
                SELECT [اسم الدورة], COUNT(*) as cnt
                FROM trainees
                GROUP BY [اسم الدورة]
                ORDER BY cnt DESC
                LIMIT 10
            """
            )
        else:
            cursor.execute(
                """
                SELECT [اسم الدورة], COUNT(*) as cnt
                FROM trainees
                WHERE substr([تاريخ بدأ الدورة],1,4) = ?
                GROUP BY [اسم الدورة]
                ORDER BY cnt DESC
                LIMIT 10
            """,
                (self.selected_year.get(),),
            )

        top_courses = cursor.fetchall()
        conn.close()

        export_btn = ctk.CTkButton(
            table_frame,
            text="تصدير Excel",
            width=120,
            fg_color="#802BA4",
            hover_color="#A64DFF",
            command=lambda: self.export_top10(top_courses),
        )
        export_btn.pack(pady=(0, 5))

        scroll_container = ctk.CTkScrollableFrame(table_frame, fg_color="transparent", height=220)
        scroll_container.pack(fill="both", expand=True, padx=5, pady=5)

        total_participants = sum([course[1] for course in top_courses]) or 1

        for index, (name, count) in enumerate(top_courses, start=1):
            if index == 1:
                rank_color = "#FFD700"
            elif index == 2:
                rank_color = "#C0C0C0"
            elif index == 3:
                rank_color = "#CD7F32"
            else:
                rank_color = "white"

            percent = (count / total_participants) * 100

            row = ctk.CTkFrame(scroll_container, fg_color="transparent")
            row.pack(fill="x", padx=5, pady=3)

            def on_enter(_, frame=row):
                frame.configure(fg_color="#132850")

            def on_leave(_, frame=row):
                frame.configure(fg_color="transparent")

            row.bind("<Enter>", on_enter)
            row.bind("<Leave>", on_leave)

            ctk.CTkLabel(
                row,
                text=f"{index}",
                width=25,
                font=("Segoe UI", 12, "bold"),
                text_color=rank_color,
            ).pack(side="left")

            ctk.CTkLabel(
                row,
                text=f"{count} ({percent:.1f}%)",
                width=80,
                font=("Segoe UI", 11, "bold"),
                text_color="#F1C40F",
            ).pack(side="left")

            name_label = ctk.CTkLabel(
                row,
                text=self.fix_arabic(name),
                font=("Segoe UI", 11),
                text_color="white",
                anchor="e",
                cursor="hand2",
            )
            name_label.pack(side="right", fill="x", expand=True)

            name_label.bind("<Button-1>", lambda _, course=name: self.open_course_details(course))

    def open_course_details(self, course_name):
        from tkinter import messagebox

        messagebox.showinfo("تفاصيل الدورة", f"تم اختيار الدورة:\n{course_name}")

    def export_top10(self, data):
        import pandas as pd
        from tkinter import filedialog, messagebox

        if not data:
            messagebox.showwarning("تنبيه", "لا توجد بيانات للتصدير")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            title="حفظ أعلى 10 دورات",
        )

        if not file_path:
            return

        total = sum([d[1] for d in data]) or 1

        df = pd.DataFrame(data, columns=["اسم الدورة", "عدد المشاركين"])
        df["النسبة %"] = df["عدد المشاركين"].apply(lambda x: round((x / total) * 100, 1))

        df.to_excel(file_path, index=False)

        messagebox.showinfo("نجاح", "تم تصدير أعلى 10 دورات بنجاح ✅")

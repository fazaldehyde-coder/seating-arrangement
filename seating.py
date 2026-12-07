import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
from pathlib import Path
from datetime import datetime

DB = Path(__file__).resolve().parent / "seating_arrangement.db"

BG = "#F2F5F3"
GREEN = "#285943"
BUTTON = "#39765A"
WHITE = "#FFFFFF"


# =====================================================
# DATABASE
# =====================================================

def connect():
    con = sqlite3.connect(DB)
    con.execute("PRAGMA foreign_keys = ON")
    return con


def initialize_database():
    with connect() as con:

        con.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                role TEXT NOT NULL,
                password TEXT NOT NULL
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_no TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                class_name TEXT NOT NULL
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS rooms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_name TEXT UNIQUE NOT NULL,
                capacity INTEGER NOT NULL
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS exams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                exam_name TEXT NOT NULL,
                subject TEXT NOT NULL,
                exam_date TEXT NOT NULL,
                exam_time TEXT NOT NULL
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS seating (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                exam_id INTEGER NOT NULL,
                student_id INTEGER NOT NULL,
                room_id INTEGER NOT NULL,
                seat_number INTEGER NOT NULL,
                UNIQUE(exam_id, student_id),
                FOREIGN KEY(exam_id) REFERENCES exams(id),
                FOREIGN KEY(student_id) REFERENCES students(id),
                FOREIGN KEY(room_id) REFERENCES rooms(id)
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS login_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                role TEXT,
                login_time TEXT
            )
        """)

        # Default Super Admin
        con.execute("""
            INSERT OR IGNORE INTO users
            (user_id, name, role, password)
            VALUES ('ADMIN001', 'Super Admin', 'Super Admin', 'Admin@123')
        """)


# =====================================================
# APPLICATION
# =====================================================

class SeatingApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Examination Seating Arrangement Generator")
        self.root.geometry("1100x700")
        self.root.configure(bg=BG)

        self.user = None
        self.show_home()

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def heading(self, parent, text):
        tk.Label(
            parent,
            text=text,
            font=("Arial", 21, "bold"),
            bg=BG,
            fg=GREEN
        ).pack(pady=15)

    def button(self, parent, text, command):
        tk.Button(
            parent,
            text=text,
            command=command,
            bg=BUTTON,
            fg=WHITE,
            width=30,
            pady=8
        ).pack(pady=5)

    def logout(self):
        self.user = None
        self.show_home()

    # =================================================
    # HOME
    # =================================================

    def show_home(self):
        self.clear()

        frame = tk.Frame(self.root, bg=BG)
        frame.pack(expand=True)

        self.heading(frame, "EXAMINATION SEATING SYSTEM")

        tk.Label(
            frame,
            text="Select your portal",
            bg=BG,
            font=("Arial", 13)
        ).pack(pady=15)

        self.button(frame, "Super Admin", self.admin_login)
        self.button(frame, "Examination Staff", self.staff_login)
        self.button(frame, "Student Seating Details", self.student_portal)

    # =================================================
    # LOGIN
    # =================================================

    def admin_login(self):
        self.login("Super Admin")

    def staff_login(self):
        self.login("Staff")

    def login(self, role):

        user_id = tk.simpledialog.askstring(
            role + " Login",
            "Enter User ID:"
        )

        if not user_id:
            return

        password = tk.simpledialog.askstring(
            role + " Login",
            "Enter Password:",
            show="*"
        )

        if not password:
            return

        with connect() as con:
            user = con.execute("""
                SELECT user_id, name, role
                FROM users
                WHERE user_id=? AND password=?
            """, (user_id.strip(), password)).fetchone()

        if not user:
            messagebox.showerror("Login Failed", "Invalid User ID or password.")
            return

        if user[2] != role:
            messagebox.showerror("Access Denied", "Incorrect portal.")
            return

        self.user = {
            "user_id": user[0],
            "name": user[1],
            "role": user[2]
        }

        with connect() as con:
            con.execute("""
                INSERT INTO login_history
                (user_id, role, login_time)
                VALUES (?, ?, ?)
            """, (
                user[0],
                user[2],
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))

        self.show_dashboard()

    # =================================================
    # STUDENT PORTAL
    # =================================================

    def student_portal(self):
        roll = tk.simpledialog.askstring(
            "Student Portal",
            "Enter your Roll Number:"
        )

        if not roll:
            return

        self.clear()
        self.heading(self.root, "STUDENT EXAMINATION DETAILS")

        with connect() as con:
            rows = con.execute("""
                SELECT s.name, s.roll_no, e.exam_name,
                       e.subject, e.exam_date, e.exam_time,
                       r.room_name, st.seat_number
                FROM seating st
                JOIN students s ON s.id=st.student_id
                JOIN exams e ON e.id=st.exam_id
                JOIN rooms r ON r.id=st.room_id
                WHERE s.roll_no=?
                ORDER BY e.exam_date
            """, (roll.strip(),)).fetchall()

        if not rows:
            tk.Label(
                self.root,
                text="No seating arrangement found for this roll number.",
                bg=BG
            ).pack(pady=30)
        else:
            for row in rows:
                text = (
                    f"Student: {row[0]}\n"
                    f"Roll Number: {row[1]}\n"
                    f"Examination: {row[2]}\n"
                    f"Subject: {row[3]}\n"
                    f"Date: {row[4]}  Time: {row[5]}\n"
                    f"Room: {row[6]}  Seat Number: {row[7]}"
                )

                tk.Label(
                    self.root,
                    text=text,
                    bg=WHITE,
                    justify="left",
                    font=("Arial", 12),
                    padx=20,
                    pady=15
                ).pack(fill="x", padx=40, pady=10)

        tk.Button(
            self.root,
            text="Back",
            command=self.show_home
        ).pack(pady=20)

    # =================================================
    # DASHBOARD
    # =================================================

    def show_dashboard(self):
        self.clear()

        self.heading(
            self.root,
            f"{self.user['role']} Dashboard"
        )

        tk.Label(
            self.root,
            text=f"Welcome, {self.user['name']}",
            bg=BG
        ).pack()

        if self.user["role"] == "Super Admin":
            self.button(self.root, "User Management", self.user_management)
            self.button(self.root, "Student Management", self.student_management)
            self.button(self.root, "Room Management", self.room_management)
            self.button(self.root, "Examination Management", self.exam_management)
            self.button(self.root, "Generate Seating Arrangement", self.generate_seating)
            self.button(self.root, "View Seating Arrangement", self.view_seating)
            self.button(self.root, "Login Monitoring", self.login_monitoring)

        else:
            self.button(self.root, "Student Management", self.student_management)
            self.button(self.root, "Room Management", self.room_management)
            self.button(self.root, "Examination Management", self.exam_management)
            self.button(self.root, "Generate Seating Arrangement", self.generate_seating)
            self.button(self.root, "View Seating Arrangement", self.view_seating)

        self.button(self.root, "Logout", self.logout)

    # =================================================
    # USER MANAGEMENT
    # =================================================

    def user_management(self):

        if self.user["role"] != "Super Admin":
            messagebox.showerror("Access Denied", "Super Admin only.")
            return

        self.clear()
        self.heading(self.root, "USER MANAGEMENT")

        form = tk.Frame(self.root, bg=BG)
        form.pack(pady=10)

        tk.Label(form, text="Name", bg=BG).grid(row=0, column=0)
        name = tk.Entry(form)
        name.grid(row=0, column=1, padx=5)

        tk.Label(form, text="Role", bg=BG).grid(row=1, column=0)
        role = ttk.Combobox(
            form,
            values=["Staff"],
            state="readonly"
        )
        role.grid(row=1, column=1, padx=5)
        role.set("Staff")

        def create_user():

            if not name.get().strip():
                messagebox.showwarning("Missing Name", "Enter a name.")
                return

            with connect() as con:
                count = con.execute(
                    "SELECT COUNT(*) FROM users WHERE role='Staff'"
                ).fetchone()[0]

                new_id = f"STAFF{count + 1:04d}"
                password = "Staff@" + str(count + 100)

                con.execute("""
                    INSERT INTO users
                    (user_id, name, role, password)
                    VALUES (?, ?, ?, ?)
                """, (
                    new_id,
                    name.get().strip(),
                    role.get(),
                    password
                ))

            messagebox.showinfo(
                "User Created",
                f"User ID: {new_id}\nPassword: {password}"
            )

            name.delete(0, tk.END)

        tk.Button(
            form,
            text="Create Staff Account",
            command=create_user,
            bg=BUTTON,
            fg=WHITE
        ).grid(row=2, column=0, columnspan=2, pady=10)

        self.back_button()

    # =================================================
    # STUDENT MANAGEMENT
    # =================================================

    def student_management(self):
        self.clear()
        self.heading(self.root, "STUDENT MANAGEMENT")

        form = tk.Frame(self.root, bg=BG)
        form.pack(pady=10)

        labels = ["Roll Number", "Student Name", "Class"]
        entries = []

        for i, label in enumerate(labels):
            tk.Label(form, text=label, bg=BG).grid(row=i, column=0)
            entry = tk.Entry(form, width=30)
            entry.grid(row=i, column=1, pady=4)
            entries.append(entry)

        def add_student():

            roll, name, class_name = [
                entry.get().strip() for entry in entries
            ]

            if not all([roll, name, class_name]):
                messagebox.showwarning(
                    "Missing Information",
                    "Fill in all student details."
                )
                return

            try:
                with connect() as con:
                    con.execute("""
                        INSERT INTO students
                        (roll_no, name, class_name)
                        VALUES (?, ?, ?)
                    """, (roll, name, class_name))

                messagebox.showinfo("Success", "Student added.")

                for entry in entries:
                    entry.delete(0, tk.END)

                refresh()

            except sqlite3.IntegrityError:
                messagebox.showerror(
                    "Duplicate Roll Number",
                    "This roll number already exists."
                )

        tk.Button(
            form,
            text="Add Student",
            command=add_student,
            bg=BUTTON,
            fg=WHITE
        ).grid(row=3, column=0, columnspan=2, pady=10)

        tree = ttk.Treeview(
            self.root,
            columns=("Roll", "Name", "Class"),
            show="headings"
        )

        for col in ("Roll", "Name", "Class"):
            tree.heading(col, text=col)

        tree.pack(fill="both", expand=True, padx=20, pady=10)

        def refresh():
            tree.delete(*tree.get_children())

            with connect() as con:
                rows = con.execute("""
                    SELECT roll_no, name, class_name
                    FROM students
                    ORDER BY roll_no
                """).fetchall()

            for row in rows:
                tree.insert("", "end", values=row)

        refresh()
        self.back_button()

    # =================================================
    # ROOM MANAGEMENT
    # =================================================

    def room_management(self):
        self.clear()
        self.heading(self.root, "EXAMINATION ROOM MANAGEMENT")

        form = tk.Frame(self.root, bg=BG)
        form.pack(pady=10)

        tk.Label(form, text="Room Name", bg=BG).grid(row=0, column=0)
        room = tk.Entry(form)
        room.grid(row=0, column=1, padx=5)

        tk.Label(form, text="Capacity", bg=BG).grid(row=1, column=0)
        capacity = tk.Entry(form)
        capacity.grid(row=1, column=1, padx=5)

        def add_room():

            try:
                room_name = room.get().strip()
                seats = int(capacity.get())

                if not room_name or seats <= 0:
                    raise ValueError

                with connect() as con:
                    con.execute("""
                        INSERT INTO rooms
                        (room_name, capacity)
                        VALUES (?, ?)
                    """, (room_name, seats))

                messagebox.showinfo("Success", "Room added.")
                room.delete(0, tk.END)
                capacity.delete(0, tk.END)
                refresh()

            except ValueError:
                messagebox.showerror(
                    "Invalid Input",
                    "Enter a room name and a positive capacity."
                )

            except sqlite3.IntegrityError:
                messagebox.showerror(
                    "Duplicate Room",
                    "This room already exists."
                )

        tk.Button(
            form,
            text="Add Room",
            command=add_room,
            bg=BUTTON,
            fg=WHITE
        ).grid(row=2, column=0, columnspan=2, pady=10)

        tree = ttk.Treeview(
            self.root,
            columns=("Room", "Capacity"),
            show="headings"
        )

        for col in ("Room", "Capacity"):
            tree.heading(col, text=col)

        tree.pack(fill="both", expand=True, padx=20, pady=10)

        def refresh():
            tree.delete(*tree.get_children())

            with connect() as con:
                rows = con.execute("""
                    SELECT room_name, capacity
                    FROM rooms
                    ORDER BY room_name
                """).fetchall()

            for row in rows:
                tree.insert("", "end", values=row)

        refresh()
        self.back_button()

    # =================================================
    # EXAM MANAGEMENT
    # =================================================

    def exam_management(self):
        self.clear()
        self.heading(self.root, "EXAMINATION MANAGEMENT")

        form = tk.Frame(self.root, bg=BG)
        form.pack(pady=10)

        labels = ["Examination Name", "Subject", "Date (YYYY-MM-DD)", "Time"]
        entries = []

        for i, label in enumerate(labels):
            tk.Label(form, text=label, bg=BG).grid(row=i, column=0)
            entry = tk.Entry(form, width=30)
            entry.grid(row=i, column=1, pady=4)
            entries.append(entry)

        def add_exam():

            values = [entry.get().strip() for entry in entries]

            if not all(values):
                messagebox.showwarning(
                    "Missing Information",
                    "Fill in all examination details."
                )
                return

            try:
                datetime.strptime(values[2], "%Y-%m-%d")

                with connect() as con:
                    con.execute("""
                        INSERT INTO exams
                        (exam_name, subject, exam_date, exam_time)
                        VALUES (?, ?, ?, ?)
                    """, values)

                messagebox.showinfo("Success", "Examination added.")

                for entry in entries:
                    entry.delete(0, tk.END)

                refresh()

            except ValueError:
                messagebox.showerror(
                    "Invalid Date",
                    "Enter date in YYYY-MM-DD format."
                )

        tk.Button(
            form,
            text="Add Examination",
            command=add_exam,
            bg=BUTTON,
            fg=WHITE
        ).grid(row=4, column=0, columnspan=2, pady=10)

        tree = ttk.Treeview(
            self.root,
            columns=("ID", "Exam", "Subject", "Date", "Time"),
            show="headings"
        )

        for col in ("ID", "Exam", "Subject", "Date", "Time"):
            tree.heading(col, text=col)

        tree.pack(fill="both", expand=True, padx=20, pady=10)

        def refresh():
            tree.delete(*tree.get_children())

            with connect() as con:
                rows = con.execute("""
                    SELECT id, exam_name, subject, exam_date, exam_time
                    FROM exams
                    ORDER BY exam_date
                """).fetchall()

            for row in rows:
                tree.insert("", "end", values=row)

        refresh()
        self.back_button()

    # =================================================
    # GENERATE SEATING ARRANGEMENT
    # =================================================

    def generate_seating(self):
        self.clear()
        self.heading(self.root, "GENERATE SEATING ARRANGEMENT")

        with connect() as con:
            exams = con.execute("""
                SELECT id, exam_name, subject, exam_date
                FROM exams
                ORDER BY exam_date
            """).fetchall()

        exam_box = ttk.Combobox(
            self.root,
            values=[
                f"{e[0]} - {e[1]} - {e[2]} - {e[3]}"
                for e in exams
            ],
            state="readonly",
            width=60
        )
        exam_box.pack(pady=10)

        def generate():

            if not exam_box.get():
                messagebox.showwarning(
                    "Select Examination",
                    "Select an examination first."
                )
                return

            exam_id = int(exam_box.get().split(" - ")[0])

            with connect() as con:

                students = con.execute("""
                    SELECT id, roll_no
                    FROM students
                    ORDER BY roll_no
                """).fetchall()

                rooms = con.execute("""
                    SELECT id, room_name, capacity
                    FROM rooms
                    ORDER BY room_name
                """).fetchall()

                if not students:
                    messagebox.showerror("Error", "No students added.")
                    return

                if not rooms:
                    messagebox.showerror("Error", "No rooms added.")
                    return

                total_capacity = sum(r[2] for r in rooms)

                if len(students) > total_capacity:
                    messagebox.showerror(
                        "Insufficient Capacity",
                        f"Students: {len(students)}\n"
                        f"Available seats: {total_capacity}"
                    )
                    return

                con.execute(
                    "DELETE FROM seating WHERE exam_id=?",
                    (exam_id,)
                )

                seat_index = 0

                for room_id, room_name, capacity in rooms:

                    for seat_number in range(1, capacity + 1):

                        if seat_index >= len(students):
                            break

                        student_id = students[seat_index][0]

                        con.execute("""
                            INSERT INTO seating
                            (exam_id, student_id, room_id, seat_number)
                            VALUES (?, ?, ?, ?)
                        """, (
                            exam_id,
                            student_id,
                            room_id,
                            seat_number
                        ))

                        seat_index += 1

            messagebox.showinfo(
                "Success",
                f"Seating generated for {len(students)} students."
            )

        tk.Button(
            self.root,
            text="Generate Seating",
            command=generate,
            bg=BUTTON,
            fg=WHITE
        ).pack(pady=20)

        self.back_button()

    # =================================================
    # VIEW SEATING ARRANGEMENT
    # =================================================

    def view_seating(self):
        self.clear()
        self.heading(self.root, "SEATING ARRANGEMENT")

        tree = ttk.Treeview(
            self.root,
            columns=(
                "Exam", "Subject", "Date",
                "Roll", "Student", "Room", "Seat"
            ),
            show="headings"
        )

        for col in (
            "Exam", "Subject", "Date",
            "Roll", "Student", "Room", "Seat"
        ):
            tree.heading(col, text=col)

        tree.pack(fill="both", expand=True, padx=20, pady=10)

        with connect() as con:
            rows = con.execute("""
                SELECT e.exam_name, e.subject, e.exam_date,
                       s.roll_no, s.name, r.room_name, st.seat_number
                FROM seating st
                JOIN exams e ON e.id=st.exam_id
                JOIN students s ON s.id=st.student_id
                JOIN rooms r ON r.id=st.room_id
                ORDER BY e.exam_date, r.room_name, st.seat_number
            """).fetchall()

        for row in rows:
            tree.insert("", "end", values=row)

        def export_csv():

            if not rows:
                messagebox.showwarning(
                    "No Data",
                    "Generate a seating arrangement first."
                )
                return

            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV Files", "*.csv")]
            )

            if not filename:
                return

            with open(filename, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file)

                writer.writerow([
                    "Examination", "Subject", "Date",
                    "Roll Number", "Student Name", "Room", "Seat"
                ])

                writer.writerows(rows)

            messagebox.showinfo("Export Complete", "CSV file saved.")

        tk.Button(
            self.root,
            text="Export to CSV",
            command=export_csv,
            bg=BUTTON,
            fg=WHITE
        ).pack(pady=5)

        self.back_button()

    # =================================================
    # LOGIN MONITORING
    # =================================================

    def login_monitoring(self):

        if self.user["role"] != "Super Admin":
            messagebox.showerror("Access Denied", "Super Admin only.")
            return

        self.clear()
        self.heading(self.root, "LOGIN MONITORING")

        tree = ttk.Treeview(
            self.root,
            columns=("User ID", "Role", "Login Time"),
            show="headings"
        )

        for col in ("User ID", "Role", "Login Time"):
            tree.heading(col, text=col)

        tree.pack(fill="both", expand=True, padx=20, pady=10)

        with connect() as con:
            rows = con.execute("""
                SELECT user_id, role, login_time
                FROM login_history
                ORDER BY id DESC
            """).fetchall()

        for row in rows:
            tree.insert("", "end", values=row)

        self.back_button()

    # =================================================
    # BACK BUTTON
    # =================================================

    def back_button(self):
        tk.Button(
            self.root,
            text="Back to Dashboard",
            command=self.show_dashboard
        ).pack(pady=10)


# =====================================================
# START
# =====================================================

if __name__ == "__main__":
    initialize_database()

    root = tk.Tk()
    app = SeatingApp(root)

    root.mainloop()
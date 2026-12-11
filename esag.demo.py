import csv
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox, filedialog, simpledialog

BG = "#F2F5F3"
GREEN = "#285943"
BUTTON = "#39765A"
WHITE = "#FFFFFF"

users = [
    {"user_id": "ADMIN001", "name": "Super Admin", "role": "Super Admin", "password": "Admin@123"},
    {"user_id": "STAFF0001", "name": "Rahul Mehta", "role": "Staff", "password": "Staff@100"},
]

students = [
    {"roll": "CS101", "name": "Aarav Sharma", "cls": "BCA 1"},
    {"roll": "CS102", "name": "Priya Verma", "cls": "BCA 1"},
    {"roll": "CS103", "name": "Rohan Das", "cls": "BCA 1"},
    {"roll": "CS104", "name": "Sneha Roy", "cls": "BCA 1"},
    {"roll": "CS105", "name": "Vikram Singh", "cls": "BCA 1"},
    {"roll": "CS106", "name": "Ananya Sen", "cls": "BCA 1"},
    {"roll": "CS201", "name": "Karan Patel", "cls": "BCA 2"},
    {"roll": "CS202", "name": "Meera Nair", "cls": "BCA 2"},
    {"roll": "CS203", "name": "Arjun Gupta", "cls": "BCA 2"},
    {"roll": "CS204", "name": "Divya Menon", "cls": "BCA 2"},
    {"roll": "CS205", "name": "Siddharth Jain", "cls": "BCA 2"},
    {"roll": "CS206", "name": "Neha Kulkarni", "cls": "BCA 2"},
]

rooms = [
    {"name": "Room 101", "capacity": 5},
    {"name": "Room 102", "capacity": 5},
    {"name": "Room 103", "capacity": 6},
]

exams = [
    {"id": 1, "name": "Mid Semester", "subject": "Data Structures", "date": "2026-12-18", "time": "10:00 AM"},
    {"id": 2, "name": "Mid Semester", "subject": "Database Systems", "date": "2026-12-21", "time": "02:00 PM"},
]

seating = []

login_history = [
    {"user_id": "ADMIN001", "role": "Super Admin", "time": "2026-12-08 09:12:31"},
    {"user_id": "STAFF0001", "role": "Staff", "time": "2026-12-08 10:05:47"},
    {"user_id": "ADMIN001", "role": "Super Admin", "time": "2026-12-09 08:58:03"},
    {"user_id": "STAFF0001", "role": "Staff", "time": "2026-12-09 11:20:15"},
    {"user_id": "STAFF0001", "role": "Staff", "time": "2026-12-10 09:41:52"},
    {"user_id": "ADMIN001", "role": "Super Admin", "time": "2026-12-10 14:33:09"},
]


def build_seating(exam_id):
    seating[:] = [s for s in seating if s["exam_id"] != exam_id]
    queue = sorted(students, key=lambda s: s["roll"])
    i = 0
    for r in sorted(rooms, key=lambda r: r["name"]):
        for seat in range(1, r["capacity"] + 1):
            if i >= len(queue):
                return
            seating.append({
                "exam_id": exam_id,
                "roll": queue[i]["roll"],
                "student": queue[i]["name"],
                "room": r["name"],
                "seat": seat,
            })
            i += 1


for _exam in exams:
    build_seating(_exam["id"])


def exam_by_id(exam_id):
    for e in exams:
        if e["id"] == exam_id:
            return e


class SeatingApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Examination Seating Arrangement Generator")
        self.root.geometry("1100x700")
        self.root.configure(bg=BG)

        self.user = None
        self.show_home()

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def heading(self, parent, text):
        tk.Label(parent, text=text, font=("Arial", 21, "bold"), bg=BG, fg=GREEN).pack(pady=15)

    def button(self, parent, text, command):
        tk.Button(parent, text=text, command=command, bg=BUTTON, fg=WHITE, width=30, pady=8).pack(pady=5)

    def back_button(self):
        tk.Button(self.root, text="Back to Dashboard", command=self.show_dashboard).pack(pady=10)

    def logout(self):
        self.user = None
        self.show_home()

    def show_home(self):
        self.clear()

        frame = tk.Frame(self.root, bg=BG)
        frame.pack(expand=True)

        self.heading(frame, "EXAMINATION SEATING SYSTEM")
        tk.Label(frame, text="Select your portal", bg=BG, font=("Arial", 13)).pack(pady=15)

        self.button(frame, "Super Admin", lambda: self.login("Super Admin"))
        self.button(frame, "Examination Staff", lambda: self.login("Staff"))
        self.button(frame, "Student Seating Details", self.student_portal)

    def login(self, role):
        found = None
        for u in users:
            if u["role"] == role:
                found = u
                break

        self.user = found
        login_history.append({
            "user_id": found["user_id"],
            "role": found["role"],
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        })
        self.show_dashboard()

    def student_portal(self):
        roll = simpledialog.askstring("Student Portal", "Enter your Roll Number:", initialvalue="CS101")
        if not roll:
            return

        roll = roll.strip()
        self.clear()
        self.heading(self.root, "STUDENT EXAMINATION DETAILS")

        matches = []
        for s in seating:
            if s["roll"] == roll:
                matches.append((exam_by_id(s["exam_id"]), s))
        matches.sort(key=lambda m: m[0]["date"])

        if not matches:
            tk.Label(
                self.root,
                text="No seating arrangement found for this roll number.",
                bg=BG
            ).pack(pady=30)
        else:
            for exam, s in matches:
                text = (
                    f"Student: {s['student']}\n"
                    f"Roll Number: {s['roll']}\n"
                    f"Examination: {exam['name']}\n"
                    f"Subject: {exam['subject']}\n"
                    f"Date: {exam['date']}  Time: {exam['time']}\n"
                    f"Room: {s['room']}  Seat Number: {s['seat']}"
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

        tk.Button(self.root, text="Back", command=self.show_home).pack(pady=20)

    def show_dashboard(self):
        self.clear()
        self.heading(self.root, f"{self.user['role']} Dashboard")
        tk.Label(self.root, text=f"Welcome, {self.user['name']}", bg=BG).pack()

        if self.user["role"] == "Super Admin":
            self.button(self.root, "User Management", self.user_management)

        self.button(self.root, "Student Management", self.student_management)
        self.button(self.root, "Room Management", self.room_management)
        self.button(self.root, "Examination Management", self.exam_management)
        self.button(self.root, "Generate Seating Arrangement", self.generate_seating)
        self.button(self.root, "View Seating Arrangement", self.view_seating)

        if self.user["role"] == "Super Admin":
            self.button(self.root, "Login Monitoring", self.login_monitoring)

        self.button(self.root, "Logout", self.logout)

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
        role = ttk.Combobox(form, values=["Staff"], state="readonly")
        role.grid(row=1, column=1, padx=5)
        role.set("Staff")

        def create_user():
            if not name.get().strip():
                messagebox.showwarning("Missing Name", "Enter a name.")
                return

            count = len([u for u in users if u["role"] == "Staff"])
            new_id = f"STAFF{count + 1:04d}"
            password = "Staff@" + str(count + 100)

            users.append({
                "user_id": new_id,
                "name": name.get().strip(),
                "role": role.get(),
                "password": password,
            })

            messagebox.showinfo("User Created", f"User ID: {new_id}\nPassword: {password}")
            name.delete(0, tk.END)

        tk.Button(
            form,
            text="Create Staff Account",
            command=create_user,
            bg=BUTTON,
            fg=WHITE
        ).grid(row=2, column=0, columnspan=2, pady=10)

        self.back_button()

    def student_management(self):
        self.clear()
        self.heading(self.root, "STUDENT MANAGEMENT")

        form = tk.Frame(self.root, bg=BG)
        form.pack(pady=10)

        entries = []
        for i, label in enumerate(["Roll Number", "Student Name", "Class"]):
            tk.Label(form, text=label, bg=BG).grid(row=i, column=0)
            e = tk.Entry(form, width=30)
            e.grid(row=i, column=1, pady=4)
            entries.append(e)

        def add_student():
            roll, name, cls = [e.get().strip() for e in entries]

            if not all([roll, name, cls]):
                messagebox.showwarning("Missing Information", "Fill in all student details.")
                return

            if any(s["roll"] == roll for s in students):
                messagebox.showerror("Duplicate Roll Number", "This roll number already exists.")
                return

            students.append({"roll": roll, "name": name, "cls": cls})
            messagebox.showinfo("Success", "Student added.")
            for e in entries:
                e.delete(0, tk.END)
            refresh()

        tk.Button(
            form,
            text="Add Student",
            command=add_student,
            bg=BUTTON,
            fg=WHITE
        ).grid(row=3, column=0, columnspan=2, pady=10)

        tree = ttk.Treeview(self.root, columns=("Roll", "Name", "Class"), show="headings")
        for col in ("Roll", "Name", "Class"):
            tree.heading(col, text=col)
        tree.pack(fill="both", expand=True, padx=20, pady=10)

        def refresh():
            tree.delete(*tree.get_children())
            for s in sorted(students, key=lambda s: s["roll"]):
                tree.insert("", "end", values=(s["roll"], s["name"], s["cls"]))

        refresh()
        self.back_button()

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
            except ValueError:
                messagebox.showerror("Invalid Input", "Enter a room name and a positive capacity.")
                return

            if any(r["name"] == room_name for r in rooms):
                messagebox.showerror("Duplicate Room", "This room already exists.")
                return

            rooms.append({"name": room_name, "capacity": seats})
            messagebox.showinfo("Success", "Room added.")
            room.delete(0, tk.END)
            capacity.delete(0, tk.END)
            refresh()

        tk.Button(
            form,
            text="Add Room",
            command=add_room,
            bg=BUTTON,
            fg=WHITE
        ).grid(row=2, column=0, columnspan=2, pady=10)

        tree = ttk.Treeview(self.root, columns=("Room", "Capacity"), show="headings")
        for col in ("Room", "Capacity"):
            tree.heading(col, text=col)
        tree.pack(fill="both", expand=True, padx=20, pady=10)

        def refresh():
            tree.delete(*tree.get_children())
            for r in sorted(rooms, key=lambda r: r["name"]):
                tree.insert("", "end", values=(r["name"], r["capacity"]))

        refresh()
        self.back_button()

    def exam_management(self):
        self.clear()
        self.heading(self.root, "EXAMINATION MANAGEMENT")

        form = tk.Frame(self.root, bg=BG)
        form.pack(pady=10)

        entries = []
        for i, label in enumerate(["Examination Name", "Subject", "Date (YYYY-MM-DD)", "Time"]):
            tk.Label(form, text=label, bg=BG).grid(row=i, column=0)
            e = tk.Entry(form, width=30)
            e.grid(row=i, column=1, pady=4)
            entries.append(e)

        def add_exam():
            name, subject, date, time = [e.get().strip() for e in entries]

            if not all([name, subject, date, time]):
                messagebox.showwarning("Missing Information", "Fill in all examination details.")
                return

            try:
                datetime.strptime(date, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Invalid Date", "Enter date in YYYY-MM-DD format.")
                return

            exams.append({
                "id": len(exams) + 1,
                "name": name,
                "subject": subject,
                "date": date,
                "time": time,
            })
            messagebox.showinfo("Success", "Examination added.")
            for e in entries:
                e.delete(0, tk.END)
            refresh()

        tk.Button(
            form,
            text="Add Examination",
            command=add_exam,
            bg=BUTTON,
            fg=WHITE
        ).grid(row=4, column=0, columnspan=2, pady=10)

        cols = ("ID", "Exam", "Subject", "Date", "Time")
        tree = ttk.Treeview(self.root, columns=cols, show="headings")
        for col in cols:
            tree.heading(col, text=col)
        tree.pack(fill="both", expand=True, padx=20, pady=10)

        def refresh():
            tree.delete(*tree.get_children())
            for e in sorted(exams, key=lambda e: e["date"]):
                tree.insert("", "end", values=(e["id"], e["name"], e["subject"], e["date"], e["time"]))

        refresh()
        self.back_button()

    def generate_seating(self):
        self.clear()
        self.heading(self.root, "GENERATE SEATING ARRANGEMENT")

        ordered = sorted(exams, key=lambda e: e["date"])
        exam_box = ttk.Combobox(
            self.root,
            values=[f"{e['id']} - {e['name']} - {e['subject']} - {e['date']}" for e in ordered],
            state="readonly",
            width=60
        )
        exam_box.pack(pady=10)

        def generate():
            if not exam_box.get():
                messagebox.showwarning("Select Examination", "Select an examination first.")
                return

            exam_id = int(exam_box.get().split(" - ")[0])

            if not students:
                messagebox.showerror("Error", "No students added.")
                return

            if not rooms:
                messagebox.showerror("Error", "No rooms added.")
                return

            total = sum(r["capacity"] for r in rooms)
            if len(students) > total:
                messagebox.showerror(
                    "Insufficient Capacity",
                    f"Students: {len(students)}\nAvailable seats: {total}"
                )
                return

            build_seating(exam_id)

            messagebox.showinfo("Success", f"Seating generated for {len(students)} students.")

        tk.Button(
            self.root,
            text="Generate Seating",
            command=generate,
            bg=BUTTON,
            fg=WHITE
        ).pack(pady=20)

        self.back_button()

    def view_seating(self):
        self.clear()
        self.heading(self.root, "SEATING ARRANGEMENT")

        cols = ("Exam", "Subject", "Date", "Roll", "Student", "Room", "Seat")
        tree = ttk.Treeview(self.root, columns=cols, show="headings")
        for col in cols:
            tree.heading(col, text=col)
        tree.pack(fill="both", expand=True, padx=20, pady=10)

        rows = []
        for s in seating:
            e = exam_by_id(s["exam_id"])
            rows.append((e["name"], e["subject"], e["date"], s["roll"], s["student"], s["room"], s["seat"]))
        rows.sort(key=lambda r: (r[2], r[5], r[6]))

        for row in rows:
            tree.insert("", "end", values=row)

        def export_csv():
            if not rows:
                messagebox.showwarning("No Data", "Generate a seating arrangement first.")
                return

            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV Files", "*.csv")]
            )
            if not filename:
                return

            with open(filename, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow([
                    "Examination", "Subject", "Date",
                    "Roll Number", "Student Name", "Room", "Seat"
                ])
                w.writerows(rows)

            messagebox.showinfo("Export Complete", "CSV file saved.")

        tk.Button(
            self.root,
            text="Export to CSV",
            command=export_csv,
            bg=BUTTON,
            fg=WHITE
        ).pack(pady=5)

        self.back_button()

    def login_monitoring(self):
        if self.user["role"] != "Super Admin":
            messagebox.showerror("Access Denied", "Super Admin only.")
            return

        self.clear()
        self.heading(self.root, "LOGIN MONITORING")

        cols = ("User ID", "Role", "Login Time")
        tree = ttk.Treeview(self.root, columns=cols, show="headings")
        for col in cols:
            tree.heading(col, text=col)
        tree.pack(fill="both", expand=True, padx=20, pady=10)

        for entry in reversed(login_history):
            tree.insert("", "end", values=(entry["user_id"], entry["role"], entry["time"]))

        self.back_button()


if __name__ == "__main__":
    root = tk.Tk()
    SeatingApp(root)
    root.mainloop()

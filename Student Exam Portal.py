"""
EduTest - Simple School Exam System
====================================
Single-file Tkinter desktop app. No database - all data lives in
Python lists/dicts and is saved to school_data.json so it survives
closing the app.

PLACEHOLDERS YOU MAY WANT TO CHANGE:
  1. DEFAULT_TEACHERS      -> teacher login username/password
  2. CLASS_OPTIONS         -> list of classes
  3. SUBJECT_OPTIONS       -> list of subjects
  4. DEFAULT_QUESTION_BANK -> seed MCQ questions (Math & English)
  5. GRADE_SCALE           -> letter grade cutoffs
  6. PASS_THRESHOLD        -> minimum % to pass an exam

FEATURES:
  - Exam time limit (auto-submits when time runs out)
  - Students can't retake an exam they've already completed
  - Right/wrong breakdown + Pass/Fail shown after submitting
  - Teacher: delete students, edit/delete bank questions, delete exams
  - Class & subject average scores
  - Search/filter students, sortable result tables
  - Confirm-before-logout, teacher can reset a student's password
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import random
from datetime import datetime

DATA_FILE = "school_data.json"

# ============================================================
# 1) PLACEHOLDER - Teacher login credentials
# ============================================================
DEFAULT_TEACHERS = [
    {"username": "teacher1", "password": "teach123"},
]

# ============================================================
# 2) PLACEHOLDER - Classes
# ============================================================
CLASS_OPTIONS = ["Class One", "Class Two"]

# ============================================================
# 3) PLACEHOLDER - Subjects
# ============================================================
SUBJECT_OPTIONS = ["Math", "English"]

# ============================================================
# 4) PLACEHOLDER - Seed question bank (Subject / Topic / MCQ)
# ============================================================
DEFAULT_QUESTION_BANK = [
    # ---- Math: Addition ----
    {"id": "Q001", "subject": "Math", "topic": "Addition", "question": "What is 2 + 3?",
     "options": {"A": "4", "B": "5", "C": "6", "D": "7"}, "answer": "B"},
    {"id": "Q002", "subject": "Math", "topic": "Addition", "question": "What is 7 + 8?",
     "options": {"A": "13", "B": "14", "C": "15", "D": "16"}, "answer": "C"},
    {"id": "Q003", "subject": "Math", "topic": "Addition", "question": "What is 10 + 15?",
     "options": {"A": "20", "B": "22", "C": "25", "D": "27"}, "answer": "C"},
    {"id": "Q004", "subject": "Math", "topic": "Addition", "question": "What is 9 + 6?",
     "options": {"A": "13", "B": "14", "C": "15", "D": "16"}, "answer": "C"},
    # ---- Math: Subtraction ----
    {"id": "Q005", "subject": "Math", "topic": "Subtraction", "question": "What is 10 - 4?",
     "options": {"A": "5", "B": "6", "C": "7", "D": "8"}, "answer": "B"},
    {"id": "Q006", "subject": "Math", "topic": "Subtraction", "question": "What is 15 - 9?",
     "options": {"A": "4", "B": "5", "C": "6", "D": "7"}, "answer": "C"},
    {"id": "Q007", "subject": "Math", "topic": "Subtraction", "question": "What is 20 - 8?",
     "options": {"A": "10", "B": "11", "C": "12", "D": "13"}, "answer": "C"},
    {"id": "Q008", "subject": "Math", "topic": "Subtraction", "question": "What is 9 - 3?",
     "options": {"A": "4", "B": "5", "C": "6", "D": "7"}, "answer": "C"},
    # ---- Math: Multiplication ----
    {"id": "Q009", "subject": "Math", "topic": "Multiplication", "question": "What is 3 x 4?",
     "options": {"A": "10", "B": "11", "C": "12", "D": "13"}, "answer": "C"},
    {"id": "Q010", "subject": "Math", "topic": "Multiplication", "question": "What is 5 x 6?",
     "options": {"A": "25", "B": "28", "C": "30", "D": "32"}, "answer": "C"},
    {"id": "Q011", "subject": "Math", "topic": "Multiplication", "question": "What is 7 x 2?",
     "options": {"A": "12", "B": "13", "C": "14", "D": "15"}, "answer": "C"},
    {"id": "Q012", "subject": "Math", "topic": "Multiplication", "question": "What is 4 x 4?",
     "options": {"A": "14", "B": "15", "C": "16", "D": "17"}, "answer": "C"},
    # ---- English: Grammar ----
    {"id": "Q013", "subject": "English", "topic": "Grammar", "question": "Choose the correct sentence:",
     "options": {"A": "She go to school", "B": "She goes to school",
                 "C": "She going to school", "D": "She gone to school"}, "answer": "B"},
    {"id": "Q014", "subject": "English", "topic": "Grammar", "question": "Which word is a noun?",
     "options": {"A": "Run", "B": "Quickly", "C": "Happy", "D": "Dog"}, "answer": "D"},
    {"id": "Q015", "subject": "English", "topic": "Grammar", "question": "Which word is a verb?",
     "options": {"A": "Table", "B": "Jump", "C": "Blue", "D": "Slowly"}, "answer": "B"},
    {"id": "Q016", "subject": "English", "topic": "Grammar", "question": "Fill in the blank: \"I ___ a student.\"",
     "options": {"A": "is", "B": "am", "C": "are", "D": "be"}, "answer": "B"},
    # ---- English: Vocabulary ----
    {"id": "Q017", "subject": "English", "topic": "Vocabulary", "question": "What is the opposite of \"Big\"?",
     "options": {"A": "Large", "B": "Huge", "C": "Small", "D": "Tall"}, "answer": "C"},
    {"id": "Q018", "subject": "English", "topic": "Vocabulary", "question": "What is a synonym for \"Happy\"?",
     "options": {"A": "Sad", "B": "Joyful", "C": "Angry", "D": "Tired"}, "answer": "B"},
    {"id": "Q019", "subject": "English", "topic": "Vocabulary", "question": "What does \"Rapid\" mean?",
     "options": {"A": "Slow", "B": "Fast", "C": "Quiet", "D": "Loud"}, "answer": "B"},
    {"id": "Q020", "subject": "English", "topic": "Vocabulary", "question": "What is the opposite of \"Hot\"?",
     "options": {"A": "Warm", "B": "Cool", "C": "Cold", "D": "Mild"}, "answer": "C"},
    # ---- English: Spelling ----
    {"id": "Q021", "subject": "English", "topic": "Spelling", "question": "Which is spelled correctly?",
     "options": {"A": "Recieve", "B": "Receive", "C": "Receeve", "D": "Receve"}, "answer": "B"},
    {"id": "Q022", "subject": "English", "topic": "Spelling", "question": "Which is spelled correctly?",
     "options": {"A": "Definately", "B": "Definitely", "C": "Definitly", "D": "Difinitely"}, "answer": "B"},
    {"id": "Q023", "subject": "English", "topic": "Spelling", "question": "Which is spelled correctly?",
     "options": {"A": "Becuase", "B": "Because", "C": "Becausse", "D": "Becase"}, "answer": "B"},
    {"id": "Q024", "subject": "English", "topic": "Spelling", "question": "Which is spelled correctly?",
     "options": {"A": "Seperate", "B": "Separate", "C": "Separete", "D": "Seprate"}, "answer": "B"},
]

# ============================================================
# 5) PLACEHOLDER - Grading scale (percentage -> letter grade)
# ============================================================
GRADE_SCALE = [
    (90, "A"),
    (80, "B+"),
    (70, "B"),
    (60, "B-"),
    (50, "C"),
    (0, "F"),
]

# ============================================================
# 6) PLACEHOLDER - Minimum percentage to "Pass"
# ============================================================
PASS_THRESHOLD = 50

# ---------------- Colors ----------------
BG = "#eef2f7"
CARD = "#ffffff"
PRIMARY = "#1f2a44"
PRIMARY_DARK = "#161d31"
ACCENT = "#3b6fe0"
ACCENT_DARK = "#2f59ba"
SUCCESS = "#1fa97c"
SUCCESS_DARK = "#188763"
DANGER = "#e0524f"
DANGER_DARK = "#bd3f3c"
MUTED = "#8392a8"
BORDER = "#dde3ec"
WHITE = "#ffffff"

FONT_FAMILY = "Segoe UI"


def calculate_grade(percentage):
    for threshold, grade in GRADE_SCALE:
        if percentage >= threshold:
            return grade
    return "F"


# ============================================================
# DATA LAYER - lists/dicts saved to a JSON file (no database)
# ============================================================
class DataStore:
    def __init__(self):
        self.students = []
        self.teachers = []
        self.question_bank = []
        self.exams = []
        self.exam_results = []
        self.load()

    def load(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    data = json.load(f)
                self.students = data.get("students", [])
                self.teachers = data.get("teachers", DEFAULT_TEACHERS)
                self.question_bank = data.get("question_bank", DEFAULT_QUESTION_BANK)
                self.exams = data.get("exams", [])
                self.exam_results = data.get("exam_results", [])
                return
            except (json.JSONDecodeError, IOError):
                pass
        # No file yet (or it was corrupt) -> start fresh with seed data
        self.students = []
        self.teachers = [dict(t) for t in DEFAULT_TEACHERS]
        self.question_bank = [dict(q) for q in DEFAULT_QUESTION_BANK]
        self.exams = []
        self.exam_results = []
        self.save()

    def save(self):
        data = {
            "students": self.students,
            "teachers": self.teachers,
            "question_bank": self.question_bank,
            "exams": self.exams,
            "exam_results": self.exam_results,
        }
        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=2)

    # ---------------- Students ----------------
    def next_student_id(self):
        n = len(self.students) + 1
        sid = f"STU{n:03d}"
        while self.find_student(sid):
            n += 1
            sid = f"STU{n:03d}"
        return sid

    def find_student(self, student_id):
        return next((s for s in self.students if s["id"] == student_id), None)

    def add_student(self, name, age, sclass, subjects, password):
        sid = self.next_student_id()
        self.students.append({
            "id": sid, "name": name, "age": age, "class": sclass,
            "subjects": subjects, "password": password,
        })
        self.save()
        return sid

    def update_student(self, student_id, name, age, sclass, subjects):
        s = self.find_student(student_id)
        if s:
            s["name"] = name
            s["age"] = age
            s["class"] = sclass
            s["subjects"] = subjects
            self.save()

    def delete_student(self, student_id):
        self.students = [s for s in self.students if s["id"] != student_id]
        self.save()

    def reset_password(self, student_id, new_password):
        s = self.find_student(student_id)
        if s:
            s["password"] = new_password
            self.save()

    # ---------------- Auth ----------------
    def check_teacher(self, username, password):
        return any(t["username"] == username and t["password"] == password for t in self.teachers)

    def check_student(self, student_id, password):
        s = self.find_student(student_id)
        return s if s and s["password"] == password else None

    # ---------------- Question bank ----------------
    def topics_for_subject(self, subject):
        return sorted({q["topic"] for q in self.question_bank if q["subject"] == subject})

    def questions_for(self, subject, topic):
        return [q for q in self.question_bank if q["subject"] == subject and q["topic"] == topic]

    def add_question(self, subject, topic, question, options, answer):
        qid = f"Q{len(self.question_bank) + 1:03d}"
        self.question_bank.append({
            "id": qid, "subject": subject, "topic": topic,
            "question": question, "options": options, "answer": answer,
        })
        self.save()

    def find_question(self, qid):
        return next((q for q in self.question_bank if q["id"] == qid), None)

    def update_question(self, qid, subject, topic, question, options, answer):
        q = self.find_question(qid)
        if q:
            q["subject"] = subject
            q["topic"] = topic
            q["question"] = question
            q["options"] = options
            q["answer"] = answer
            self.save()

    def delete_question(self, qid):
        self.question_bank = [q for q in self.question_bank if q["id"] != qid]
        self.save()

    # ---------------- Exams (created by teacher) ----------------
    def add_exam(self, subject, topic, num_questions, time_limit_minutes=0):
        eid = f"EX{len(self.exams) + 1:03d}"
        self.exams.append({
            "id": eid, "subject": subject, "topic": topic,
            "num_questions": num_questions,
            "time_limit_minutes": time_limit_minutes,
        })
        self.save()
        return eid

    def find_exam(self, exam_id):
        return next((e for e in self.exams if e["id"] == exam_id), None)

    def delete_exam(self, exam_id):
        self.exams = [e for e in self.exams if e["id"] != exam_id]
        self.save()

    def exams_for_subjects(self, subjects):
        return [e for e in self.exams if e["subject"] in subjects]

    def has_taken(self, student_id, exam_id):
        return any(r["student_id"] == student_id and r.get("exam_id") == exam_id for r in self.exam_results)

    # ---------------- Results ----------------
    def record_result(self, student_id, student_name, exam, score, total, percentage, grade):
        passed = percentage >= PASS_THRESHOLD
        self.exam_results.append({
            "student_id": student_id,
            "student_name": student_name,
            "exam_id": exam["id"],
            "subject": exam["subject"],
            "topic": exam["topic"],
            "score": score,
            "total": total,
            "percentage": round(percentage, 1),
            "grade": grade,
            "passed": passed,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        })
        self.save()

    def results_for_student(self, student_id):
        return [r for r in self.exam_results if r["student_id"] == student_id]

    def class_subject_averages(self):
        """Group results by (class, subject) -> average %, attempt count."""
        groups = {}
        for r in self.exam_results:
            student = self.find_student(r["student_id"])
            sclass = student["class"] if student else "Unknown"
            key = (sclass, r["subject"])
            groups.setdefault(key, []).append(r["percentage"])
        rows = []
        for (sclass, subject), pcts in sorted(groups.items()):
            rows.append({
                "class": sclass,
                "subject": subject,
                "average": round(sum(pcts) / len(pcts), 1),
                "attempts": len(pcts),
            })
        return rows


# ============================================================
# UI HELPERS
# ============================================================
def make_header(parent, text, subtitle=None):
    bar = tk.Frame(parent, bg=PRIMARY)
    bar.pack(fill="x")
    inner = tk.Frame(bar, bg=PRIMARY)
    inner.pack(fill="x", padx=24, pady=(16, 12))
    tk.Label(inner, text=text, bg=PRIMARY, fg=WHITE, font=(FONT_FAMILY, 20, "bold")).pack(anchor="w")
    if subtitle:
        tk.Label(inner, text=subtitle, bg=PRIMARY, fg="#b9c2d6", font=(FONT_FAMILY, 10)).pack(anchor="w", pady=(2, 0))
    tk.Frame(bar, bg=ACCENT, height=3).pack(fill="x")


def make_card(parent, **kwargs):
    """A white rounded-feeling card with a thin border."""
    outer = tk.Frame(parent, bg=BORDER)
    inner_pad = kwargs.pop("pad", 1)
    outer.pack_propagate(True)
    card = tk.Frame(outer, bg=CARD)
    card.pack(fill="both", expand=True, padx=inner_pad, pady=inner_pad)
    return outer, card


def make_button(parent, text, command, color=ACCENT, width=24):
    hover_map = {ACCENT: ACCENT_DARK, SUCCESS: SUCCESS_DARK, DANGER: DANGER_DARK, PRIMARY: PRIMARY_DARK}
    hover_color = hover_map.get(color, color)
    btn = tk.Button(parent, text=text, command=command, bg=color, fg=WHITE,
                     activebackground=hover_color, activeforeground=WHITE,
                     font=(FONT_FAMILY, 11, "bold"), relief="flat", width=width,
                     bd=0, padx=10, pady=10, cursor="hand2")
    btn.bind("<Enter>", lambda e: btn.config(bg=hover_color))
    btn.bind("<Leave>", lambda e: btn.config(bg=color))
    return btn


def make_entry(parent, width=28, show=None):
    return tk.Entry(parent, font=(FONT_FAMILY, 11), width=width, show=show,
                     relief="solid", bd=1, highlightthickness=1,
                     highlightbackground=BORDER, highlightcolor=ACCENT)


def make_password_field(parent, width=28):
    """Returns (frame, entry). Includes a Show/Hide toggle button next to the entry
    so passwords can be revealed while typing."""
    frame = tk.Frame(parent, bg=BG)
    entry = make_entry(frame, width=width, show="*")
    entry.pack(side="left")

    state = {"visible": False}

    def toggle():
        state["visible"] = not state["visible"]
        entry.config(show="" if state["visible"] else "*")
        toggle_btn.config(text="Hide" if state["visible"] else "Show")

    toggle_btn = tk.Button(frame, text="Show", command=toggle, bg="#e7ecf4", fg=PRIMARY,
                            activebackground="#dbe2ef", relief="flat", bd=0,
                            font=(FONT_FAMILY, 9, "bold"), cursor="hand2", padx=8, pady=4)
    toggle_btn.pack(side="left", padx=(6, 0))
    return frame, entry


def make_scrollable(parent):
    """Returns (outer_frame, inner_frame). Put widgets in inner_frame."""
    canvas = tk.Canvas(parent, bg=BG, highlightthickness=0)
    scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
    inner = tk.Frame(canvas, bg=BG)

    inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=inner, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    return canvas, inner


def sort_treeview_column(tree, col, reverse):
    data = [(tree.set(k, col), k) for k in tree.get_children("")]

    def sort_key(pair):
        val = pair[0]
        cleaned = val.replace("%", "").split("/")[0].strip()
        try:
            return (0, float(cleaned))
        except ValueError:
            return (1, val.lower())

    data.sort(key=sort_key, reverse=reverse)
    for index, (_, k) in enumerate(data):
        tree.move(k, "", index)
    tree.heading(col, command=lambda: sort_treeview_column(tree, col, not reverse))


def make_treeview(parent, columns, headings):
    outer = tk.Frame(parent, bg=BG)
    outer.pack(fill="both", expand=True, padx=24, pady=10)
    frame = tk.Frame(outer, bg=BORDER)
    frame.pack(fill="both", expand=True, padx=1, pady=1)
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=12)
    for col, head in zip(columns, headings):
        tree.heading(col, text=head, command=lambda c=col: sort_treeview_column(tree, c, False))
        tree.column(col, width=120, anchor="center")
    tree.tag_configure("odd", background="#f6f8fb")
    tree.tag_configure("even", background=CARD)
    vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)
    tree.pack(side="left", fill="both", expand=True)
    vsb.pack(side="right", fill="y")
    return tree


# ============================================================
# MAIN APP
# ============================================================
class SchoolApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("EduTest - School Exam System")
        self.geometry("900x650")
        self.minsize(800, 560)
        self.configure(bg=BG)

        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", font=(FONT_FAMILY, 10), rowheight=28,
                        background=CARD, fieldbackground=CARD, borderwidth=0)
        style.configure("Treeview.Heading", font=(FONT_FAMILY, 10, "bold"),
                        background=PRIMARY, foreground=WHITE, relief="flat", padding=6)
        style.map("Treeview.Heading", background=[("active", ACCENT_DARK)])
        style.map("Treeview", background=[("selected", ACCENT)], foreground=[("selected", WHITE)])
        style.configure("TCombobox", font=(FONT_FAMILY, 11), padding=4)
        style.configure("Vertical.TScrollbar", background=BORDER, troughcolor=BG, arrowsize=14)

        self.data = DataStore()
        self.current_teacher = None
        self.current_student = None

        self.container = tk.Frame(self, bg=BG)
        self.container.pack(fill="both", expand=True)

        self.show_role_select()

    def clear(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def confirm_logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to log out?"):
            self.show_role_select()

    # ---------------------------------------------------------------
    # ROLE SELECT / LOGIN
    # ---------------------------------------------------------------
    def show_role_select(self):
        self.current_teacher = None
        self.current_student = None
        self.clear()
        make_header(self.container, "EduTest", "Choose how you'd like to log in")

        body = tk.Frame(self.container, bg=BG)
        body.pack(expand=True)
        tk.Label(body, text="Welcome", bg=BG, fg=PRIMARY, font=(FONT_FAMILY, 16, "bold")).pack(pady=(0, 18))
        make_button(body, "Academy (Teacher) Login", self.show_teacher_login, ACCENT).pack(pady=10)
        make_button(body, "Student Login", self.show_student_login, SUCCESS).pack(pady=10)

    def show_teacher_login(self):
        self.clear()
        make_header(self.container, "Academy Login")
        outer = tk.Frame(self.container, bg=BG)
        outer.pack(expand=True)
        card_outer, body = make_card(outer)
        card_outer.pack(padx=20, pady=20)
        body.config(padx=30, pady=26)

        tk.Label(body, text="Username", bg=CARD, font=(FONT_FAMILY, 11)).grid(row=0, column=0, sticky="e", pady=8, padx=6)
        user_entry = make_entry(body)
        user_entry.grid(row=0, column=1, pady=8)

        tk.Label(body, text="Password", bg=CARD, font=(FONT_FAMILY, 11)).grid(row=1, column=0, sticky="e", pady=8, padx=6)
        pass_frame, pass_entry = make_password_field(body)
        pass_frame.config(bg=CARD)
        pass_frame.grid(row=1, column=1, pady=8, sticky="w")

        def do_login():
            if self.data.check_teacher(user_entry.get().strip(), pass_entry.get().strip()):
                self.current_teacher = user_entry.get().strip()
                self.show_teacher_dashboard()
            else:
                messagebox.showerror("Login Failed", "Incorrect username or password.")

        make_button(body, "Login", do_login, SUCCESS).grid(row=2, column=0, columnspan=2, pady=(16, 6))
        make_button(body, "Back", self.show_role_select, PRIMARY).grid(row=3, column=0, columnspan=2)

    def show_student_login(self):
        self.clear()
        make_header(self.container, "Student Login")
        outer = tk.Frame(self.container, bg=BG)
        outer.pack(expand=True)
        card_outer, body = make_card(outer)
        card_outer.pack(padx=20, pady=20)
        body.config(padx=30, pady=26)

        tk.Label(body, text="Student ID", bg=CARD, font=(FONT_FAMILY, 11)).grid(row=0, column=0, sticky="e", pady=8, padx=6)
        id_entry = make_entry(body)
        id_entry.grid(row=0, column=1, pady=8)

        tk.Label(body, text="Password", bg=CARD, font=(FONT_FAMILY, 11)).grid(row=1, column=0, sticky="e", pady=8, padx=6)
        pass_frame, pass_entry = make_password_field(body)
        pass_frame.config(bg=CARD)
        pass_frame.grid(row=1, column=1, pady=8, sticky="w")

        def do_login():
            student = self.data.check_student(id_entry.get().strip(), pass_entry.get().strip())
            if student:
                self.current_student = student
                self.show_student_dashboard()
            else:
                messagebox.showerror("Login Failed", "Incorrect Student ID or password.")

        make_button(body, "Login", do_login, SUCCESS).grid(row=2, column=0, columnspan=2, pady=(16, 6))
        make_button(body, "Back", self.show_role_select, PRIMARY).grid(row=3, column=0, columnspan=2)

    # ---------------------------------------------------------------
    # TEACHER DASHBOARD
    # ---------------------------------------------------------------
    def show_teacher_dashboard(self):
        self.clear()
        make_header(self.container, "Teacher Dashboard", f"Logged in as {self.current_teacher}")
        body = tk.Frame(self.container, bg=BG)
        body.pack(expand=True, pady=10)

        buttons = [
            ("Register Student", self.show_register_student, ACCENT),
            ("Edit Student", self.show_edit_student, ACCENT),
            ("View Students", self.show_view_students, ACCENT),
            ("Add Exam Question", self.show_add_question, ACCENT),
            ("Manage Questions", self.show_manage_questions, ACCENT),
            ("Create Exam", self.show_create_exam, ACCENT),
            ("Manage Exams", self.show_manage_exams, ACCENT),
            ("View All Results", self.show_view_results, ACCENT),
            ("Class & Subject Averages", self.show_class_averages, ACCENT),
            ("Logout", self.confirm_logout, DANGER),
        ]
        for i, (text, cmd, color) in enumerate(buttons):
            make_button(body, text, cmd, color).grid(row=i // 2, column=i % 2, padx=14, pady=8)

    def show_register_student(self):
        self.clear()
        make_header(self.container, "Register Student")
        canvas, body = make_scrollable(self.container)
        card_outer, form = make_card(body)
        card_outer.pack(pady=20)
        form.config(padx=26, pady=22)

        tk.Label(form, text="Name", bg=CARD, font=(FONT_FAMILY, 11)).grid(row=0, column=0, sticky="e", pady=8, padx=6)
        name_entry = make_entry(form, width=28)
        name_entry.grid(row=0, column=1, pady=8)

        tk.Label(form, text="Age", bg=CARD, font=(FONT_FAMILY, 11)).grid(row=1, column=0, sticky="e", pady=8, padx=6)
        age_entry = make_entry(form, width=28)
        age_entry.grid(row=1, column=1, pady=8)

        tk.Label(form, text="Class", bg=CARD, font=(FONT_FAMILY, 11)).grid(row=2, column=0, sticky="e", pady=8, padx=6)
        class_box = ttk.Combobox(form, values=CLASS_OPTIONS, state="readonly", width=26)
        class_box.grid(row=2, column=1, pady=8)
        class_box.current(0)

        tk.Label(form, text="Subjects", bg=CARD, font=(FONT_FAMILY, 11)).grid(row=3, column=0, sticky="ne", pady=8, padx=6)
        subj_frame = tk.Frame(form, bg=CARD)
        subj_frame.grid(row=3, column=1, sticky="w", pady=8)
        subj_vars = {}
        for subj in SUBJECT_OPTIONS:
            var = tk.BooleanVar()
            tk.Checkbutton(subj_frame, text=subj, variable=var, bg=CARD, font=(FONT_FAMILY, 10)).pack(anchor="w")
            subj_vars[subj] = var

        tk.Label(form, text="Password", bg=CARD, font=(FONT_FAMILY, 11)).grid(row=4, column=0, sticky="e", pady=8, padx=6)
        pass_frame, pass_entry = make_password_field(form, width=28)
        pass_frame.config(bg=CARD)
        pass_frame.grid(row=4, column=1, pady=8, sticky="w")

        def submit():
            name = name_entry.get().strip()
            age = age_entry.get().strip()
            sclass = class_box.get()
            subjects = [s for s, v in subj_vars.items() if v.get()]
            password = pass_entry.get().strip()

            if not name or not age or not password:
                messagebox.showerror("Missing info", "Please fill in name, age and password.")
                return
            if not age.isdigit():
                messagebox.showerror("Invalid age", "Age must be a number.")
                return
            if not subjects:
                messagebox.showerror("Missing subjects", "Select at least one subject.")
                return

            sid = self.data.add_student(name, int(age), sclass, subjects, password)
            messagebox.showinfo(
                "Student Registered",
                f"{name} was registered successfully.\n\nStudent ID: {sid}\nPassword: {password}\n\n"
                "Give these login details to the student."
            )
            self.show_teacher_dashboard()

        btn_row = tk.Frame(form, bg=BG)
        btn_row.grid(row=5, column=0, columnspan=2, pady=18)
        make_button(btn_row, "Register", submit, SUCCESS).pack(side="left", padx=6)
        make_button(btn_row, "Back", self.show_teacher_dashboard, PRIMARY).pack(side="left", padx=6)

    def show_edit_student(self):
        self.clear()
        make_header(self.container, "Edit Student")
        body = tk.Frame(self.container, bg=BG)
        body.pack(pady=20)

        if not self.data.students:
            tk.Label(body, text="No students registered yet.", bg=BG, font=(FONT_FAMILY, 11)).pack(pady=20)
            make_button(body, "Back", self.show_teacher_dashboard, PRIMARY).pack()
            return

        options = [f'{s["id"]} - {s["name"]}' for s in self.data.students]
        tk.Label(body, text="Select Student", bg=BG, font=(FONT_FAMILY, 11)).grid(row=0, column=0, sticky="e", padx=6, pady=8)
        picker = ttk.Combobox(body, values=options, state="readonly", width=30)
        picker.grid(row=0, column=1, pady=8)

        form_holder = tk.Frame(body, bg=BG)
        form_holder.grid(row=1, column=0, columnspan=2)

        widgets = {}

        def load_student(event=None):
            for w in form_holder.winfo_children():
                w.destroy()
            idx = picker.current()
            if idx < 0:
                return
            student = self.data.students[idx]

            card_outer, form_holder_card = make_card(form_holder)
            card_outer.pack(pady=10)
            form_holder_card.config(padx=26, pady=22)

            tk.Label(form_holder_card, text="Name", bg=CARD, font=(FONT_FAMILY, 11)).grid(row=0, column=0, sticky="e", pady=8, padx=6)
            name_entry = make_entry(form_holder_card, width=28)
            name_entry.insert(0, student["name"])
            name_entry.grid(row=0, column=1, pady=8)

            tk.Label(form_holder_card, text="Age", bg=CARD, font=(FONT_FAMILY, 11)).grid(row=1, column=0, sticky="e", pady=8, padx=6)
            age_entry = make_entry(form_holder_card, width=28)
            age_entry.insert(0, str(student["age"]))
            age_entry.grid(row=1, column=1, pady=8)

            tk.Label(form_holder_card, text="Class", bg=CARD, font=(FONT_FAMILY, 11)).grid(row=2, column=0, sticky="e", pady=8, padx=6)
            class_box = ttk.Combobox(form_holder_card, values=CLASS_OPTIONS, state="readonly", width=26)
            class_box.set(student["class"])
            class_box.grid(row=2, column=1, pady=8)

            tk.Label(form_holder_card, text="Subjects", bg=CARD, font=(FONT_FAMILY, 11)).grid(row=3, column=0, sticky="ne", pady=8, padx=6)
            subj_frame = tk.Frame(form_holder_card, bg=CARD)
            subj_frame.grid(row=3, column=1, sticky="w", pady=8)
            subj_vars = {}
            for subj in SUBJECT_OPTIONS:
                var = tk.BooleanVar(value=subj in student["subjects"])
                tk.Checkbutton(subj_frame, text=subj, variable=var, bg=CARD, font=(FONT_FAMILY, 10)).pack(anchor="w")
                subj_vars[subj] = var

            note = tk.Label(form_holder_card, text="(Grades can't be edited here - they're recorded automatically.)",
                              bg=CARD, fg=MUTED, font=(FONT_FAMILY, 9, "italic"))
            note.grid(row=4, column=0, columnspan=2, pady=(0, 8))

            tk.Label(form_holder_card, text="Current Password", bg=CARD, font=(FONT_FAMILY, 11)).grid(row=5, column=0, sticky="e", pady=8, padx=6)
            current_pass_frame, current_pass_entry = make_password_field(form_holder_card, width=28)
            current_pass_frame.config(bg=CARD)
            current_pass_entry.insert(0, student["password"])
            current_pass_entry.config(state="readonly", readonlybackground=WHITE)
            current_pass_frame.grid(row=5, column=1, pady=8, sticky="w")

            tk.Label(form_holder_card, text="New Password", bg=CARD, font=(FONT_FAMILY, 11)).grid(row=6, column=0, sticky="e", pady=8, padx=6)
            new_pass_frame, new_pass_entry = make_password_field(form_holder_card, width=28)
            new_pass_frame.config(bg=CARD)
            new_pass_frame.grid(row=6, column=1, pady=8, sticky="w")
            tk.Label(form_holder_card, text="(leave blank to keep current password)", bg=CARD, fg=MUTED,
                      font=(FONT_FAMILY, 9, "italic")).grid(row=7, column=0, columnspan=2, pady=(0, 8))

            def save():
                name = name_entry.get().strip()
                age = age_entry.get().strip()
                sclass = class_box.get()
                subjects = [s for s, v in subj_vars.items() if v.get()]
                new_password = new_pass_entry.get().strip()
                if not name or not age:
                    messagebox.showerror("Missing info", "Name and age are required.")
                    return
                if not age.isdigit():
                    messagebox.showerror("Invalid age", "Age must be a number.")
                    return
                if not subjects:
                    messagebox.showerror("Missing subjects", "Select at least one subject.")
                    return
                self.data.update_student(student["id"], name, int(age), sclass, subjects)
                if new_password:
                    self.data.reset_password(student["id"], new_password)
                    messagebox.showinfo("Saved", f"{name}'s details were updated.\nNew password: {new_password}")
                else:
                    messagebox.showinfo("Saved", f"{name}'s details were updated.")
                self.show_teacher_dashboard()

            btn_row = tk.Frame(form_holder_card, bg=CARD)
            btn_row.grid(row=8, column=0, columnspan=2, pady=10)
            make_button(btn_row, "Save Changes", save, SUCCESS).pack(side="left", padx=6)
            widgets["save"] = save

        picker.bind("<<ComboboxSelected>>", load_student)

        make_button(body, "Back", self.show_teacher_dashboard, PRIMARY).grid(row=2, column=0, columnspan=2, pady=14)

    def show_view_students(self):
        self.clear()
        make_header(self.container, "All Students")

        filter_bar = tk.Frame(self.container, bg=BG)
        filter_bar.pack(fill="x", padx=20, pady=(10, 0))

        tk.Label(filter_bar, text="Search name:", bg=BG, font=("Segoe UI", 10)).pack(side="left", padx=(0, 6))
        search_entry = tk.Entry(filter_bar, font=("Segoe UI", 10), width=20)
        search_entry.pack(side="left", padx=(0, 16))

        tk.Label(filter_bar, text="Class:", bg=BG, font=("Segoe UI", 10)).pack(side="left", padx=(0, 6))
        class_filter = ttk.Combobox(filter_bar, values=["All"] + CLASS_OPTIONS, state="readonly", width=14)
        class_filter.current(0)
        class_filter.pack(side="left")

        tree = make_treeview(
            self.container,
            ("id", "name", "age", "class", "subjects"),
            ("Student ID", "Name", "Age", "Class", "Subjects"),
        )

        def refresh(*_):
            tree.delete(*tree.get_children())
            query = search_entry.get().strip().lower()
            sclass = class_filter.get()
            for s in self.data.students:
                if query and query not in s["name"].lower():
                    continue
                if sclass != "All" and s["class"] != sclass:
                    continue
                tree.insert("", "end", values=(s["id"], s["name"], s["age"], s["class"], ", ".join(s["subjects"])))

        search_entry.bind("<KeyRelease>", refresh)
        class_filter.bind("<<ComboboxSelected>>", refresh)
        refresh()

        def delete_selected():
            sel = tree.selection()
            if not sel:
                messagebox.showinfo("Select a student", "Click a row first to select a student to delete.")
                return
            values = tree.item(sel[0], "values")
            sid, name = values[0], values[1]
            if messagebox.askyesno("Delete Student", f"Delete {name} ({sid})? This can't be undone."):
                self.data.delete_student(sid)
                refresh()

        btn_row = tk.Frame(self.container, bg=BG)
        btn_row.pack(pady=10)
        make_button(btn_row, "Delete Selected", delete_selected, DANGER).pack(side="left", padx=6)
        make_button(btn_row, "Back", self.show_teacher_dashboard, PRIMARY).pack(side="left", padx=6)

    def show_add_question(self):
        self.clear()
        make_header(self.container, "Add Exam Question")
        canvas, body = make_scrollable(self.container)
        form = tk.Frame(body, bg=BG)
        form.pack(pady=20)

        tk.Label(form, text="Subject", bg=BG, font=("Segoe UI", 11)).grid(row=0, column=0, sticky="e", pady=8, padx=6)
        subj_box = ttk.Combobox(form, values=SUBJECT_OPTIONS, state="readonly", width=26)
        subj_box.grid(row=0, column=1, pady=8)
        subj_box.current(0)

        tk.Label(form, text="Topic", bg=BG, font=("Segoe UI", 11)).grid(row=1, column=0, sticky="e", pady=8, padx=6)
        topic_entry = tk.Entry(form, font=("Segoe UI", 11), width=28)
        topic_entry.grid(row=1, column=1, pady=8)

        tk.Label(form, text="Question", bg=BG, font=("Segoe UI", 11)).grid(row=2, column=0, sticky="e", pady=8, padx=6)
        question_entry = tk.Entry(form, font=("Segoe UI", 11), width=40)
        question_entry.grid(row=2, column=1, pady=8)

        option_entries = {}
        for i, letter in enumerate(["A", "B", "C", "D"]):
            tk.Label(form, text=f"Option {letter}", bg=BG, font=("Segoe UI", 11)).grid(row=3 + i, column=0, sticky="e", pady=6, padx=6)
            e = tk.Entry(form, font=("Segoe UI", 11), width=28)
            e.grid(row=3 + i, column=1, pady=6)
            option_entries[letter] = e

        tk.Label(form, text="Correct Answer", bg=BG, font=("Segoe UI", 11)).grid(row=7, column=0, sticky="e", pady=8, padx=6)
        answer_box = ttk.Combobox(form, values=["A", "B", "C", "D"], state="readonly", width=26)
        answer_box.grid(row=7, column=1, pady=8)
        answer_box.current(0)

        def submit():
            subject = subj_box.get()
            topic = topic_entry.get().strip()
            question = question_entry.get().strip()
            options = {k: e.get().strip() for k, e in option_entries.items()}
            answer = answer_box.get()

            if not topic or not question or not all(options.values()):
                messagebox.showerror("Missing info", "Please fill in the topic, question and all four options.")
                return

            self.data.add_question(subject, topic, question, options, answer)
            messagebox.showinfo("Question Added", f'Added to {subject} - "{topic}".')
            self.show_teacher_dashboard()

        btn_row = tk.Frame(form, bg=BG)
        btn_row.grid(row=8, column=0, columnspan=2, pady=18)
        make_button(btn_row, "Add Question", submit, SUCCESS).pack(side="left", padx=6)
        make_button(btn_row, "Back", self.show_teacher_dashboard, PRIMARY).pack(side="left", padx=6)

    def show_manage_questions(self):
        self.clear()
        make_header(self.container, "Manage Questions", "Edit or delete questions in the bank")

        tree = make_treeview(
            self.container,
            ("id", "subject", "topic", "question", "answer"),
            ("ID", "Subject", "Topic", "Question", "Answer"),
        )
        tree.column("question", width=260, anchor="w")

        def refresh():
            tree.delete(*tree.get_children())
            for q in self.data.question_bank:
                tree.insert("", "end", values=(q["id"], q["subject"], q["topic"], q["question"], q["answer"]))

        refresh()

        def get_selected():
            sel = tree.selection()
            if not sel:
                messagebox.showinfo("Select a question", "Click a row first.")
                return None
            qid = tree.item(sel[0], "values")[0]
            return self.data.find_question(qid)

        def edit_selected():
            q = get_selected()
            if q:
                self.show_edit_question(q)

        def delete_selected():
            q = get_selected()
            if not q:
                return
            if messagebox.askyesno("Delete Question", f'Delete "{q["question"]}"? This can\'t be undone.'):
                self.data.delete_question(q["id"])
                refresh()

        btn_row = tk.Frame(self.container, bg=BG)
        btn_row.pack(pady=10)
        make_button(btn_row, "Edit Selected", edit_selected, ACCENT).pack(side="left", padx=6)
        make_button(btn_row, "Delete Selected", delete_selected, DANGER).pack(side="left", padx=6)
        make_button(btn_row, "Back", self.show_teacher_dashboard, PRIMARY).pack(side="left", padx=6)

    def show_edit_question(self, q):
        self.clear()
        make_header(self.container, "Edit Question")
        canvas, body = make_scrollable(self.container)
        form = tk.Frame(body, bg=BG)
        form.pack(pady=20)

        tk.Label(form, text="Subject", bg=BG, font=("Segoe UI", 11)).grid(row=0, column=0, sticky="e", pady=8, padx=6)
        subj_box = ttk.Combobox(form, values=SUBJECT_OPTIONS, state="readonly", width=26)
        subj_box.set(q["subject"])
        subj_box.grid(row=0, column=1, pady=8)

        tk.Label(form, text="Topic", bg=BG, font=("Segoe UI", 11)).grid(row=1, column=0, sticky="e", pady=8, padx=6)
        topic_entry = tk.Entry(form, font=("Segoe UI", 11), width=28)
        topic_entry.insert(0, q["topic"])
        topic_entry.grid(row=1, column=1, pady=8)

        tk.Label(form, text="Question", bg=BG, font=("Segoe UI", 11)).grid(row=2, column=0, sticky="e", pady=8, padx=6)
        question_entry = tk.Entry(form, font=("Segoe UI", 11), width=40)
        question_entry.insert(0, q["question"])
        question_entry.grid(row=2, column=1, pady=8)

        option_entries = {}
        for i, letter in enumerate(["A", "B", "C", "D"]):
            tk.Label(form, text=f"Option {letter}", bg=BG, font=("Segoe UI", 11)).grid(row=3 + i, column=0, sticky="e", pady=6, padx=6)
            e = tk.Entry(form, font=("Segoe UI", 11), width=28)
            e.insert(0, q["options"][letter])
            e.grid(row=3 + i, column=1, pady=6)
            option_entries[letter] = e

        tk.Label(form, text="Correct Answer", bg=BG, font=("Segoe UI", 11)).grid(row=7, column=0, sticky="e", pady=8, padx=6)
        answer_box = ttk.Combobox(form, values=["A", "B", "C", "D"], state="readonly", width=26)
        answer_box.set(q["answer"])
        answer_box.grid(row=7, column=1, pady=8)

        def submit():
            subject = subj_box.get()
            topic = topic_entry.get().strip()
            question = question_entry.get().strip()
            options = {k: e.get().strip() for k, e in option_entries.items()}
            answer = answer_box.get()

            if not topic or not question or not all(options.values()):
                messagebox.showerror("Missing info", "Please fill in the topic, question and all four options.")
                return

            self.data.update_question(q["id"], subject, topic, question, options, answer)
            messagebox.showinfo("Question Updated", f'{q["id"]} was updated.')
            self.show_manage_questions()

        btn_row = tk.Frame(form, bg=BG)
        btn_row.grid(row=8, column=0, columnspan=2, pady=18)
        make_button(btn_row, "Save Changes", submit, SUCCESS).pack(side="left", padx=6)
        make_button(btn_row, "Back", self.show_manage_questions, PRIMARY).pack(side="left", padx=6)

    def show_create_exam(self):
        self.clear()
        make_header(self.container, "Create Exam")
        body = tk.Frame(self.container, bg=BG)
        body.pack(pady=20)

        tk.Label(body, text="Subject", bg=BG, font=("Segoe UI", 11)).grid(row=0, column=0, sticky="e", pady=8, padx=6)
        subj_box = ttk.Combobox(body, values=SUBJECT_OPTIONS, state="readonly", width=26)
        subj_box.grid(row=0, column=1, pady=8)
        subj_box.current(0)

        tk.Label(body, text="Topic", bg=BG, font=("Segoe UI", 11)).grid(row=1, column=0, sticky="e", pady=8, padx=6)
        topic_box = ttk.Combobox(body, state="readonly", width=26)
        topic_box.grid(row=1, column=1, pady=8)

        avail_label = tk.Label(body, text="", bg=BG, fg="#7f8c8d", font=("Segoe UI", 9, "italic"))
        avail_label.grid(row=2, column=0, columnspan=2)

        def refresh_topics(event=None):
            topics = self.data.topics_for_subject(subj_box.get())
            topic_box["values"] = topics
            if topics:
                topic_box.current(0)
                update_avail()
            else:
                topic_box.set("")
                avail_label.config(text="No questions yet for this subject - add some first.")

        def update_avail(event=None):
            subject = subj_box.get()
            topic = topic_box.get()
            if subject and topic:
                count = len(self.data.questions_for(subject, topic))
                avail_label.config(text=f"{count} question(s) available for this topic.")

        subj_box.bind("<<ComboboxSelected>>", refresh_topics)
        topic_box.bind("<<ComboboxSelected>>", update_avail)
        refresh_topics()

        tk.Label(body, text="Number of Questions", bg=BG, font=("Segoe UI", 11)).grid(row=3, column=0, sticky="e", pady=8, padx=6)
        num_spin = tk.Spinbox(body, from_=1, to=50, width=10, font=("Segoe UI", 11))
        num_spin.grid(row=3, column=1, sticky="w", pady=8)

        tk.Label(body, text="Time Limit (minutes)", bg=BG, font=("Segoe UI", 11)).grid(row=4, column=0, sticky="e", pady=8, padx=6)
        time_spin = tk.Spinbox(body, from_=0, to=180, width=10, font=("Segoe UI", 11))
        time_spin.delete(0, "end")
        time_spin.insert(0, "10")
        time_spin.grid(row=4, column=1, sticky="w", pady=8)
        tk.Label(body, text="(0 = no time limit)", bg=BG, fg="#7f8c8d", font=("Segoe UI", 9, "italic")).grid(
            row=5, column=0, columnspan=2)

        def submit():
            subject = subj_box.get()
            topic = topic_box.get()
            if not subject or not topic:
                messagebox.showerror("Missing info", "Choose a subject and topic first.")
                return
            try:
                num = int(num_spin.get())
            except ValueError:
                messagebox.showerror("Invalid number", "Number of questions must be a whole number.")
                return
            try:
                time_limit = int(time_spin.get())
            except ValueError:
                messagebox.showerror("Invalid number", "Time limit must be a whole number.")
                return
            available = len(self.data.questions_for(subject, topic))
            if num < 1:
                messagebox.showerror("Invalid number", "Exam needs at least 1 question.")
                return
            if num > available:
                messagebox.showerror(
                    "Not enough questions",
                    f"Only {available} question(s) exist for {subject} - {topic}. "
                    f"Add more questions or lower the count."
                )
                return
            eid = self.data.add_exam(subject, topic, num, time_limit)
            limit_text = f"{time_limit} minute time limit" if time_limit > 0 else "no time limit"
            messagebox.showinfo("Exam Created", f"Exam {eid} created: {subject} - {topic} ({num} questions, {limit_text}).")
            self.show_teacher_dashboard()

        btn_row = tk.Frame(body, bg=BG)
        btn_row.grid(row=6, column=0, columnspan=2, pady=18)
        make_button(btn_row, "Create Exam", submit, SUCCESS).pack(side="left", padx=6)
        make_button(btn_row, "Back", self.show_teacher_dashboard, PRIMARY).pack(side="left", padx=6)

    def show_view_results(self):
        self.clear()
        make_header(self.container, "All Exam Results")
        tree = make_treeview(
            self.container,
            ("student", "subject", "topic", "score", "pct", "grade", "result", "date"),
            ("Student", "Subject", "Topic", "Score", "%", "Grade", "Result", "Date"),
        )
        for r in self.data.exam_results:
            passed = r.get("passed", r["percentage"] >= PASS_THRESHOLD)
            tree.insert("", "end", values=(
                f'{r["student_name"]} ({r["student_id"]})', r["subject"], r["topic"],
                f'{r["score"]}/{r["total"]}', f'{r["percentage"]}%', r["grade"],
                "Pass" if passed else "Fail", r["date"]
            ))
        make_button(self.container, "Back", self.show_teacher_dashboard, PRIMARY).pack(pady=10)

    def show_manage_exams(self):
        self.clear()
        make_header(self.container, "Manage Exams", "Delete exams you no longer want students to take")

        tree = make_treeview(
            self.container,
            ("id", "subject", "topic", "num", "time"),
            ("Exam ID", "Subject", "Topic", "Questions", "Time Limit"),
        )

        def refresh():
            tree.delete(*tree.get_children())
            for e in self.data.exams:
                limit = e.get("time_limit_minutes", 0)
                limit_text = f"{limit} min" if limit else "No limit"
                tree.insert("", "end", values=(e["id"], e["subject"], e["topic"], e["num_questions"], limit_text))

        refresh()

        def delete_selected():
            sel = tree.selection()
            if not sel:
                messagebox.showinfo("Select an exam", "Click a row first to select an exam to delete.")
                return
            eid = tree.item(sel[0], "values")[0]
            if messagebox.askyesno("Delete Exam", f"Delete exam {eid}? Students will no longer be able to take it."):
                self.data.delete_exam(eid)
                refresh()

        btn_row = tk.Frame(self.container, bg=BG)
        btn_row.pack(pady=10)
        make_button(btn_row, "Delete Selected", delete_selected, DANGER).pack(side="left", padx=6)
        make_button(btn_row, "Back", self.show_teacher_dashboard, PRIMARY).pack(side="left", padx=6)

    def show_class_averages(self):
        self.clear()
        make_header(self.container, "Class & Subject Averages")
        rows = self.data.class_subject_averages()
        if not rows:
            tk.Label(self.container, text="No exam results recorded yet.", bg=BG, font=("Segoe UI", 11)).pack(pady=30)
        else:
            tree = make_treeview(
                self.container,
                ("class", "subject", "average", "attempts"),
                ("Class", "Subject", "Average %", "Attempts"),
            )
            for row in rows:
                tree.insert("", "end", values=(row["class"], row["subject"], f'{row["average"]}%', row["attempts"]))
        make_button(self.container, "Back", self.show_teacher_dashboard, PRIMARY).pack(pady=10)

    # ---------------------------------------------------------------
    # STUDENT DASHBOARD
    # ---------------------------------------------------------------
    def show_student_dashboard(self):
        self.clear()
        s = self.current_student
        make_header(self.container, "Student Dashboard", f'{s["name"]} - {s["class"]} ({s["id"]})')
        body = tk.Frame(self.container, bg=BG)
        body.pack(expand=True)

        make_button(body, "Take Exam", self.show_take_exam_list, ACCENT).pack(pady=12)
        make_button(body, "My Results", self.show_my_results, ACCENT).pack(pady=12)
        make_button(body, "Logout", self.confirm_logout, DANGER).pack(pady=12)

    def show_take_exam_list(self):
        self.clear()
        make_header(self.container, "Available Exams")
        body = tk.Frame(self.container, bg=BG)
        body.pack(expand=True, pady=10)

        all_exams = self.data.exams_for_subjects(self.current_student["subjects"])
        exams = [e for e in all_exams if not self.data.has_taken(self.current_student["id"], e["id"])]

        if not all_exams:
            tk.Label(body, text="No exams available for your subjects yet.", bg=BG, font=("Segoe UI", 11)).pack(pady=20)
        elif not exams:
            tk.Label(body, text="You've completed all available exams. Nice work!", bg=BG, font=("Segoe UI", 11)).pack(pady=20)
        else:
            for exam in exams:
                limit = exam.get("time_limit_minutes", 0)
                limit_text = f", {limit} min limit" if limit else ""
                label = f'{exam["subject"]} - {exam["topic"]} ({exam["num_questions"]} questions{limit_text})'
                make_button(body, label, lambda ex=exam: self.show_exam_page(ex), ACCENT, width=40).pack(pady=6)
            tk.Label(body, text="(Completed exams won't appear here again.)", bg=BG, fg="#7f8c8d",
                      font=("Segoe UI", 9, "italic")).pack(pady=(10, 0))

        make_button(self.container, "Back", self.show_student_dashboard, PRIMARY).pack(pady=14)

    def show_exam_page(self, exam):
        self.clear()
        time_limit = int(exam.get("time_limit_minutes", 0) or 0)
        subtitle = f'{exam["topic"]} - {time_limit} minute limit' if time_limit else exam["topic"]
        make_header(self.container, f'{exam["subject"]} Exam', subtitle)

        pool = self.data.questions_for(exam["subject"], exam["topic"])
        num = min(exam["num_questions"], len(pool))
        questions = random.sample(pool, num)

        timer_label = None
        if time_limit:
            timer_label = tk.Label(self.container, text="", bg=BG, fg=DANGER, font=("Segoe UI", 12, "bold"))
            timer_label.pack(pady=(6, 0))

        canvas, body = make_scrollable(self.container)
        rows = []

        for i, q in enumerate(questions, start=1):
            qframe = tk.Frame(body, bg=WHITE, padx=14, pady=12)
            qframe.pack(fill="x", padx=20, pady=8)
            tk.Label(qframe, text=f'{i}. {q["question"]}', bg=WHITE, font=("Segoe UI", 11, "bold"),
                      wraplength=700, justify="left").pack(anchor="w")
            var = tk.StringVar(value="")
            radios = []
            for letter in ["A", "B", "C", "D"]:
                rb = tk.Radiobutton(qframe, text=f'{letter}. {q["options"][letter]}', variable=var, value=letter,
                                      bg=WHITE, font=("Segoe UI", 10), anchor="w", justify="left")
                rb.pack(anchor="w")
                radios.append(rb)
            feedback = tk.Label(qframe, text="", bg=WHITE, font=("Segoe UI", 9, "italic"), justify="left")
            feedback.pack(anchor="w", pady=(4, 0))
            rows.append({"q": q, "var": var, "frame": qframe, "radios": radios, "feedback": feedback})

        summary_label = tk.Label(body, text="", bg=BG, font=("Segoe UI", 13, "bold"))
        summary_label.pack(pady=(6, 0))

        btn_row = tk.Frame(body, bg=BG)
        btn_row.pack(pady=16)

        timer_state = {"job": None, "seconds": time_limit * 60}

        def stop_timer():
            if timer_state["job"] is not None:
                try:
                    self.after_cancel(timer_state["job"])
                except Exception:
                    pass
                timer_state["job"] = None

        def grade_and_review(auto_submitted=False):
            stop_timer()
            score = sum(1 for row in rows if row["var"].get() == row["q"]["answer"])
            total = len(rows)
            percentage = (score / total) * 100 if total else 0
            grade = calculate_grade(percentage)
            passed = percentage >= PASS_THRESHOLD

            self.data.record_result(
                self.current_student["id"], self.current_student["name"],
                exam, score, total, percentage, grade
            )

            for row in rows:
                chosen = row["var"].get()
                correct = row["q"]["answer"]
                for rb in row["radios"]:
                    rb.config(state="disabled")
                color = "#eafaf1" if chosen == correct else "#fdedec"
                row["frame"].config(bg=color)
                for child in row["frame"].winfo_children():
                    child.config(bg=color)
                if chosen == correct:
                    row["feedback"].config(text=f"Your answer: {chosen} - Correct", fg=SUCCESS)
                else:
                    chosen_text = chosen if chosen else "No answer"
                    row["feedback"].config(
                        text=f"Your answer: {chosen_text} - Incorrect (correct answer: {correct})", fg=DANGER
                    )

            result_text = "PASS" if passed else "FAIL"
            prefix = "Time's up! Exam auto-submitted.\n" if auto_submitted else ""
            summary_label.config(
                text=f'{prefix}Score: {score}/{total}  |  {percentage:.1f}%  |  Grade: {grade}  |  {result_text}',
                fg=SUCCESS if passed else DANGER
            )

            submit_btn.pack_forget()
            cancel_btn.pack_forget()
            continue_btn.pack(side="left", padx=6)

        def submit_exam():
            unanswered = [i + 1 for i, row in enumerate(rows) if not row["var"].get()]
            if unanswered:
                proceed = messagebox.askyesno(
                    "Unanswered Questions",
                    f"Question(s) {', '.join(map(str, unanswered))} are unanswered and will be marked wrong. "
                    "Submit anyway?"
                )
                if not proceed:
                    return
            grade_and_review(auto_submitted=False)

        def cancel_exam():
            stop_timer()
            self.show_take_exam_list()

        submit_btn = make_button(btn_row, "Submit Exam", submit_exam, SUCCESS)
        submit_btn.pack(side="left", padx=6)
        cancel_btn = make_button(btn_row, "Cancel", cancel_exam, DANGER)
        cancel_btn.pack(side="left", padx=6)
        continue_btn = make_button(btn_row, "Continue", self.show_student_dashboard, ACCENT)

        if time_limit:
            def tick():
                if timer_state["seconds"] <= 0:
                    timer_label.config(text="Time's up!")
                    grade_and_review(auto_submitted=True)
                    return
                mins, secs = divmod(timer_state["seconds"], 60)
                timer_label.config(text=f"Time Remaining: {mins:02d}:{secs:02d}")
                timer_state["seconds"] -= 1
                timer_state["job"] = self.after(1000, tick)
            tick()

    def show_my_results(self):
        self.clear()
        make_header(self.container, "My Results")
        tree = make_treeview(
            self.container,
            ("subject", "topic", "score", "pct", "grade", "result", "date"),
            ("Subject", "Topic", "Score", "%", "Grade", "Result", "Date"),
        )
        for r in self.data.results_for_student(self.current_student["id"]):
            passed = r.get("passed", r["percentage"] >= PASS_THRESHOLD)
            tree.insert("", "end", values=(
                r["subject"], r["topic"], f'{r["score"]}/{r["total"]}', f'{r["percentage"]}%', r["grade"],
                "Pass" if passed else "Fail", r["date"]
            ))
        make_button(self.container, "Back", self.show_student_dashboard, PRIMARY).pack(pady=10)


if __name__ == "__main__":
    app = SchoolApp()
    app.mainloop()
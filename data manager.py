"""
logic.py
--------
BUSINESS LOGIC LAYER for the Quality Education Student Management System.

Everything that "thinks" lives here: authentication, validation, the GPA
calculation engine, attendance compliance checks, and financial summaries.
This module knows nothing about Tkinter and nothing about how data is
physically stored -- it only talks to data_manager.py. That separation is
what lets the GUI (gui.py) be replaced or redesigned without ever touching
this file.
"""

from datetime import date
import data_manager as dm

# ---------------------------------------------------------------------------
# Grade point scale used by the GPA engine
# ---------------------------------------------------------------------------
GRADE_POINTS = {
    "A": 4.0, "A-": 3.7,
    "B+": 3.3, "B": 3.0, "B-": 2.7,
    "C+": 2.3, "C": 2.0, "C-": 1.7,
    "D+": 1.3, "D": 1.0,
    "F": 0.0,
}


class ValidationError(Exception):
    """Raised when input fails a business rule -- the GUI shows this message."""
    pass


# ---------------------------------------------------------------------------
# Authentication Service
# ---------------------------------------------------------------------------
class AuthService:

    @staticmethod
    def login(username, password):
        """Return the matching user record or raise ValidationError."""
        if not username or not password:
            raise ValidationError("Username and password are required.")
        users = dm.get_collection("users")
        for user in users:
            if user["username"].lower() == username.strip().lower() and user["password"] == password:
                return user
        raise ValidationError("Invalid username or password.")

    @staticmethod
    def change_password(username, old_password, new_password):
        if len(new_password) < 6:
            raise ValidationError("New password must be at least 6 characters long.")
        users = dm.get_collection("users")
        for user in users:
            if user["username"] == username:
                if user["password"] != old_password:
                    raise ValidationError("Current password is incorrect.")
                user["password"] = new_password
                dm.replace_collection("users", users)
                return True
        raise ValidationError("User not found.")


# ---------------------------------------------------------------------------
# GPA Engine
# ---------------------------------------------------------------------------
class GPAEngine:

    @staticmethod
    def grade_to_points(grade):
        if grade not in GRADE_POINTS:
            raise ValidationError(f"Unrecognized grade '{grade}'.")
        return GRADE_POINTS[grade]

    @staticmethod
    def calculate_gpa(student_id):
        """
        Cumulative GPA = sum(credits * grade_points) / sum(credits)
        Returns a dict with gpa, total_credits and a per-course breakdown.
        """
        results = [r for r in dm.get_collection("results") if r["student_id"] == student_id]
        courses = {c["code"]: c for c in dm.get_collection("courses")}

        if not results:
            return {"gpa": 0.0, "total_credits": 0, "breakdown": []}

        total_points, total_credits, breakdown = 0.0, 0, []
        for r in results:
            course = courses.get(r["course_code"])
            credits = course["credits"] if course else 0
            points = GPAEngine.grade_to_points(r["grade"])
            total_points += points * credits
            total_credits += credits
            breakdown.append({
                "course_code": r["course_code"],
                "title": course["title"] if course else r["course_code"],
                "credits": credits,
                "grade": r["grade"],
                "semester": r.get("semester", ""),
            })

        gpa = round(total_points / total_credits, 2) if total_credits else 0.0
        return {"gpa": gpa, "total_credits": total_credits, "breakdown": breakdown}

    @staticmethod
    def classification(gpa):
        """A small, distinctive touch: translate the GPA into an honors band."""
        if gpa >= 3.7:
            return "First Class Honors"
        if gpa >= 3.3:
            return "Second Class Honors (Upper)"
        if gpa >= 2.7:
            return "Second Class Honors (Lower)"
        if gpa >= 2.0:
            return "Third Class / Pass"
        return "Below Pass Threshold"

    @staticmethod
    def record_result(student_id, course_code, grade, semester):
        if grade not in GRADE_POINTS:
            raise ValidationError(f"'{grade}' is not a valid grade.")
        if not any(c["code"] == course_code for c in dm.get_collection("courses")):
            raise ValidationError(f"Course '{course_code}' does not exist.")

        results = dm.get_collection("results")
        for r in results:
            if r["student_id"] == student_id and r["course_code"] == course_code and r["semester"] == semester:
                r["grade"] = grade
                dm.replace_collection("results", results)
                return
        results.append({"student_id": student_id, "course_code": course_code,
                         "grade": grade, "semester": semester})
        dm.replace_collection("results", results)


# ---------------------------------------------------------------------------
# Attendance Service
# ---------------------------------------------------------------------------
class AttendanceService:

    @staticmethod
    def get_summary(student_id):
        threshold = dm.get_settings().get("attendance_requirement", 75)
        records = [a for a in dm.get_collection("attendance") if a["student_id"] == student_id]
        summary, total_present, total_sessions = [], 0, 0
        for a in records:
            pct = round((a["present"] / a["total"]) * 100, 1) if a["total"] else 0.0
            total_present += a["present"]
            total_sessions += a["total"]
            summary.append({
                "course_code": a["course_code"],
                "present": a["present"],
                "total": a["total"],
                "percentage": pct,
                "compliant": pct >= threshold,
            })
        overall = round((total_present / total_sessions) * 100, 1) if total_sessions else 0.0
        return {"overall_percentage": overall, "threshold": threshold,
                "compliant": overall >= threshold, "courses": summary}

    @staticmethod
    def mark_attendance(student_id, course_code, attended_today):
        records = dm.get_collection("attendance")
        for a in records:
            if a["student_id"] == student_id and a["course_code"] == course_code:
                a["total"] += 1
                if attended_today:
                    a["present"] += 1
                dm.replace_collection("attendance", records)
                return
        records.append({"student_id": student_id, "course_code": course_code,
                         "present": 1 if attended_today else 0, "total": 1})
        dm.replace_collection("attendance", records)


# ---------------------------------------------------------------------------
# Finance Service
# ---------------------------------------------------------------------------
class FinanceService:

    @staticmethod
    def get_summary(student_id):
        payments = dm.get_collection("payments")
        record = next((p for p in payments if p["student_id"] == student_id), None)
        if not record:
            return {"total_fee": 0.0, "amount_paid": 0.0, "balance": 0.0, "history": []}
        balance = round(record["total_fee"] - record["amount_paid"], 2)
        return {
            "total_fee": record["total_fee"],
            "amount_paid": record["amount_paid"],
            "balance": balance,
            "history": sorted(record["history"], key=lambda h: h["date"], reverse=True),
        }

    @staticmethod
    def record_payment(student_id, amount):
        if amount <= 0:
            raise ValidationError("Payment amount must be greater than zero.")
        payments = dm.get_collection("payments")
        for p in payments:
            if p["student_id"] == student_id:
                p["amount_paid"] = round(p["amount_paid"] + amount, 2)
                p["history"].append({"date": str(date.today()), "amount": amount})
                dm.replace_collection("payments", payments)
                return
        payments.append({"student_id": student_id, "total_fee": amount, "amount_paid": amount,
                          "history": [{"date": str(date.today()), "amount": amount}]})
        dm.replace_collection("payments", payments)


# ---------------------------------------------------------------------------
# Student Service (CRUD + validation)
# ---------------------------------------------------------------------------
class StudentService:

    @staticmethod
    def list_students():
        return dm.get_collection("students")

    @staticmethod
    def get_student(student_id):
        for s in dm.get_collection("students"):
            if s["student_id"] == student_id:
                return s
        raise ValidationError(f"Student '{student_id}' not found.")

    @staticmethod
    def add_student(student_id, full_name, program, year):
        if not student_id or not full_name:
            raise ValidationError("Student ID and full name are required.")
        students = dm.get_collection("students")
        if any(s["student_id"] == student_id for s in students):
            raise ValidationError(f"Student ID '{student_id}' already exists.")
        try:
            year = int(year)
        except ValueError:
            raise ValidationError("Year must be a whole number.")
        students.append({"student_id": student_id, "full_name": full_name,
                          "program": program, "year": year, "courses": [], "theme": "light"})
        dm.replace_collection("students", students)

    @staticmethod
    def update_student(student_id, **fields):
        students = dm.get_collection("students")
        for s in students:
            if s["student_id"] == student_id:
                s.update({k: v for k, v in fields.items() if v not in (None, "")})
                dm.replace_collection("students", students)
                return
        raise ValidationError(f"Student '{student_id}' not found.")

    @staticmethod
    def delete_student(student_id):
        students = dm.get_collection("students")
        remaining = [s for s in students if s["student_id"] != student_id]
        if len(remaining) == len(students):
            raise ValidationError(f"Student '{student_id}' not found.")
        dm.replace_collection("students", remaining)

    @staticmethod
    def enroll_in_course(student_id, course_code):
        if not any(c["code"] == course_code for c in dm.get_collection("courses")):
            raise ValidationError(f"Course '{course_code}' does not exist.")
        students = dm.get_collection("students")
        for s in students:
            if s["student_id"] == student_id:
                if course_code in s["courses"]:
                    raise ValidationError("Student is already enrolled in this course.")
                s["courses"].append(course_code)
                dm.replace_collection("students", students)
                return
        raise ValidationError(f"Student '{student_id}' not found.")

    @staticmethod
    def set_theme(student_id, theme):
        StudentService.update_student(student_id, theme=theme)


# ---------------------------------------------------------------------------
# Course Service
# ---------------------------------------------------------------------------
class CourseService:

    @staticmethod
    def list_courses():
        return dm.get_collection("courses")

    @staticmethod
    def add_course(code, title, credits):
        if not code or not title:
            raise ValidationError("Course code and title are required.")
        try:
            credits = int(credits)
            if credits <= 0:
                raise ValueError
        except ValueError:
            raise ValidationError("Credits must be a positive whole number.")
        courses = dm.get_collection("courses")
        if any(c["code"] == code for c in courses):
            raise ValidationError(f"Course code '{code}' already exists.")
        courses.append({"code": code, "title": title, "credits": credits})
        dm.replace_collection("courses", courses)

    @staticmethod
    def delete_course(code):
        courses = dm.get_collection("courses")
        remaining = [c for c in courses if c["code"] != code]
        if len(remaining) == len(courses):
            raise ValidationError(f"Course '{code}' not found.")
        dm.replace_collection("courses", remaining)


# ---------------------------------------------------------------------------
# Settings Service (admin-configurable academic settings)
# ---------------------------------------------------------------------------
class SettingsService:

    @staticmethod
    def get():
        return dm.get_settings()

    @staticmethod
    def update(current_semester=None, academic_year=None, attendance_requirement=None):
        updates = {}
        if current_semester:
            updates["current_semester"] = current_semester
        if academic_year:
            updates["academic_year"] = academic_year
        if attendance_requirement is not None:
            try:
                pct = int(attendance_requirement)
            except ValueError:
                raise ValidationError("Attendance requirement must be a whole number percentage.")
            if not (0 <= pct <= 100):
                raise ValidationError("Attendance requirement must be between 0 and 100.")
            updates["attendance_requirement"] = pct
        dm.update_settings(updates)


# ---------------------------------------------------------------------------
# Dashboard aggregator -- a unique convenience layer the GUI calls once
# instead of stitching four services together itself.
# ---------------------------------------------------------------------------
class DashboardService:

    @staticmethod
    def student_overview(student_id):
        student = StudentService.get_student(student_id)
        gpa_data = GPAEngine.calculate_gpa(student_id)
        attendance = AttendanceService.get_summary(student_id)
        finance = FinanceService.get_summary(student_id)
        return {
            "student": student,
            "gpa": gpa_data["gpa"],
            "classification": GPAEngine.classification(gpa_data["gpa"]),
            "total_credits": gpa_data["total_credits"],
            "attendance_percentage": attendance["overall_percentage"],
            "attendance_compliant": attendance["compliant"],
            "balance": finance["balance"],
        }

    @staticmethod
    def institution_overview():
        students = StudentService.list_students()
        courses = CourseService.list_courses()
        payments = dm.get_collection("payments")
        outstanding = round(sum(p["total_fee"] - p["amount_paid"] for p in payments), 2)
        gpas = [GPAEngine.calculate_gpa(s["student_id"])["gpa"] for s in students]
        avg_gpa = round(sum(gpas) / len(gpas), 2) if gpas else 0.0
        return {
            "total_students": len(students),
            "total_courses": len(courses),
            "outstanding_fees": outstanding,
            "average_gpa": avg_gpa,
        }
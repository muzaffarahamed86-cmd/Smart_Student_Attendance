import json
import datetime
import os

DATA_FILE = "students_data.json"

# === Load and Save ===
def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
        except json.JSONDecodeError:
            data = {}
    else:
        data = {}

    # Ensure required keys exist
    data.setdefault("students", {})
    data.setdefault("attendance", {})
    data.setdefault("marks", {})

    # Remove any stray blank IDs
    for section in ["students", "attendance", "marks"]:
        if "" in data[section]:
            del data[section][""]

    # Keep data clean — only for valid student IDs
    valid_ids = set(data["students"].keys())
    data["attendance"] = {k: v for k, v in data["attendance"].items() if k in valid_ids}
    data["marks"] = {k: v for k, v in data["marks"].items() if k in valid_ids}

    return data


def save_data(data):
    # Keep data consistent before saving
    valid_ids = set(data["students"].keys())
    data["attendance"] = {k: v for k, v in data["attendance"].items() if k in valid_ids}
    data["marks"] = {k: v for k, v in data["marks"].items() if k in valid_ids}

    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)


# === Generate Student ID (auto + fill missing gaps) ===
def generate_student_id(data):
    existing_ids = sorted([int(i) for i in data["students"].keys()]) if data["students"] else []
    new_id = 1
    for i in existing_ids:
        if i == new_id:
            new_id += 1
        else:
            break
    return str(new_id).zfill(3)


# === Add Student ===
def add_student(data):
    student_id = generate_student_id(data)
    print(f"\n🆕 Assigned Student ID: {student_id}")

    name = input("Enter Student Name: ").strip()
    if not name:
        print("❌ Name cannot be empty.")
        return

    data["students"][student_id] = name
    data["attendance"][student_id] = []
    data["marks"][student_id] = []
    save_data(data)

    print(f"✅ Student '{name}' added successfully with ID {student_id}!\n")


# === View All Students ===
def view_all_students(data):
    print("\n=== Student List ===")
    if not data["students"]:
        print("⚠️ No students found.")
        return

    print(f"{'ID':<10} {'Name'}")
    print("-" * 30)
    for sid, name in sorted(data["students"].items(), key=lambda x: int(x[0])):
        print(f"{sid:<10} {name}")
    print("-" * 30)


# === Remove Student ===
def remove_student(data):
    print("\n=== Remove a Student ===")
    if not data["students"]:
        print("⚠️ No students found.")
        return

    view_all_students(data)
    sid = input("Enter Student ID to remove: ").strip()

    if sid not in data["students"]:
        print("❌ Invalid ID.")
        return

    confirm = input(f"Are you sure you want to delete {data['students'][sid]} (y/n)? ").lower()
    if confirm != "y":
        print("❎ Deletion cancelled.")
        return

    del data["students"][sid]
    data["attendance"].pop(sid, None)
    data["marks"].pop(sid, None)
    save_data(data)

    print(f"✅ Student ID {sid} removed successfully!\n")


# === Date Validation ===
def get_valid_date():
    today = datetime.date.today()
    while True:
        date_input = input("Enter date (dd-mm-yyyy) or press Enter for today: ").strip()
        if not date_input:
            return today.strftime("%d-%m-%Y")

        try:
            chosen = datetime.datetime.strptime(date_input, "%d-%m-%Y").date()
            diff = (today - chosen).days
            if diff < 0:
                print("❌ Cannot mark future dates.")
            elif diff > 7:
                print("❌ Can only mark attendance for the past 7 days.")
            else:
                return chosen.strftime("%d-%m-%Y")
        except ValueError:
            print("❌ Invalid format. Use dd-mm-yyyy.")


# === Attendance ===
def mark_attendance(data):
    date = get_valid_date()
    print(f"\n📅 Marking attendance for {date}\n")

    if not data["students"]:
        print("⚠️ No students found.")
        return

    for sid, name in sorted(data["students"].items(), key=lambda x: int(x[0])):
        existing = [r for r in data["attendance"].get(sid, []) if r["date"] == date]
        if existing:
            print(f"⚠️ {name} (ID:{sid}) already marked. Skipping.")
            continue

        while True:
            status = input(f"Is {name} (ID:{sid}) present? (y/n): ").lower()
            if status in ["y", "n"]:
                data["attendance"].setdefault(sid, []).append({"date": date, "status": status})
                break
            else:
                print("Enter only 'y' or 'n'.")

    save_data(data)
    print("✅ Attendance recorded successfully!\n")


# === Marks ===
def enter_marks(data):
    print("\n📘 Enter Marks for Students\n")
    if not data["students"]:
        print("⚠️ No students found.")
        return

    subjects = ["Language", "English", "Maths", "Science"]

    for sid, name in sorted(data["students"].items(), key=lambda x: int(x[0])):
        print(f"\nEntering marks for {name} (ID:{sid})")
        marks_entry = {}
        for subject in subjects:
            while True:
                try:
                    mark = float(input(f"Enter marks for {subject} (0-100): "))
                    if 0 <= mark <= 100:
                        marks_entry[subject] = mark
                        break
                    else:
                        print("⚠️ Enter between 0–100.")
                except ValueError:
                    print("❌ Enter numeric value only.")
        data["marks"].setdefault(sid, []).append(marks_entry)

    save_data(data)
    print("✅ Marks saved successfully!\n")


# === Attendance Report ===
def view_attendance_report(data):
    print("\n=== Attendance Report ===")
    if not data["students"]:
        print("⚠️ No students found.")
        return

    for sid, name in sorted(data["students"].items(), key=lambda x: int(x[0])):
        records = data["attendance"].get(sid, [])
        if not records:
            print(f"{name} (ID:{sid}) - No data.")
            continue

        total = len(records)
        present = sum(1 for r in records if r["status"] == "y")
        percent = (present / total) * 100
        print(f"{name} (ID:{sid}) → Present: {present}/{total} ({percent:.2f}%)")
    print("=========================\n")


# === Performance Summary ===
def generate_performance_summary(data):
    print("\n=== Performance Summary ===")
    if not data["students"]:
        print("⚠️ No students found.")
        return

    for sid, name in sorted(data["students"].items(), key=lambda x: int(x[0])):
        marks_list = data["marks"].get(sid, [])
        if marks_list:
            last_entry = marks_list[-1]
            avg = sum(last_entry.values()) / len(last_entry)
        else:
            avg = 0
            last_entry = {}

        attendance = data["attendance"].get(sid, [])
        present = sum(1 for r in attendance if r["status"] == "y")
        attendance_pct = (present / len(attendance)) * 100 if attendance else 0

        if avg >= 85:
            grade = "A"
        elif avg >= 70:
            grade = "B"
        elif avg >= 50:
            grade = "C"
        else:
            grade = "D"

        print(f"\nStudent: {name} (ID:{sid})")
        print(f" - Attendance: {attendance_pct:.2f}%")
        print(f" - Average Marks: {avg:.2f}")
        print(f" - Grade: {grade}")
    print("===========================\n")


# === Main Menu ===
def main():
    data = load_data()

    while True:
        print("\n===== Smart Student Tracker =====")
        print("1. Add New Student")
        print("2. Mark Attendance")
        print("3. Enter Marks")
        print("4. View Attendance Report")
        print("5. Generate Performance Summary")
        print("6. View All Students")
        print("7. Remove a Student")
        print("8. Exit")

        choice = input("Enter choice (1-8): ").strip()

        if choice == "1":
            add_student(data)
        elif choice == "2":
            mark_attendance(data)
        elif choice == "3":
            enter_marks(data)
        elif choice == "4":
            view_attendance_report(data)
        elif choice == "5":
            generate_performance_summary(data)
        elif choice == "6":
            view_all_students(data)
        elif choice == "7":
            remove_student(data)
        elif choice == "8":
            print("👋 Exiting... Data saved.")
            break
        else:
            print("❌ Invalid choice. Try again.")


if __name__ == "__main__":
    main()

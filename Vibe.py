#Shamari Jones
#CIS261
#WK10 VIBE Coding

import math
import os
import sys
from pathlib import Path
from typing import TypedDict


DATA_FILE = Path("student_grades.txt")


class StudentRecord(TypedDict):
    name: str
    id: str
    test1: float
    test2: float
    test3: float
    average: float
    grade: str


def calculate_grade(average: float) -> str:
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def make_student(name: str, student_id: str, scores: list[float]) -> StudentRecord:
    average = sum(scores) / 3
    return {
        "name": name,
        "id": student_id,
        "test1": scores[0],
        "test2": scores[1],
        "test3": scores[2],
        "average": average,
        "grade": calculate_grade(average),
    }


def prompt_text(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if not value:
            print("This field cannot be blank.")
        elif "|" in value:
            print("Please do not use the | character in this field.")
        else:
            return value


def prompt_score(test_number: int) -> float:
    while True:
        try:
            score = float(input(f"Test {test_number} score (0-100): ").strip())
        except ValueError:
            print("Enter a valid number.")
            continue
        if not math.isfinite(score) or not 0 <= score <= 100:
            print("Score must be between 0 and 100.")
            continue
        return score


def add_student(students: list[StudentRecord]) -> None:
    print("\nAdd Student")
    name = prompt_text("Name: ")
    student_id = prompt_text("Student ID: ")
    scores = [prompt_score(number) for number in range(1, 4)]
    student = make_student(name, student_id, scores)
    students.append(student)
    print(
        f"Added {student['name']} (ID: {student['id']}), "
        f"average {student['average']:.2f}, grade {student['grade']}."
    )


def display_students(students: list[StudentRecord]) -> None:
    if not students:
        print("\nNo student records to display.")
        return

    headers = ("Name", "Student ID", "Test 1", "Test 2", "Test 3", "Average", "Grade")
    rows = [
        (
            student["name"],
            student["id"],
            f"{student['test1']:.2f}",
            f"{student['test2']:.2f}",
            f"{student['test3']:.2f}",
            f"{student['average']:.2f}",
            student["grade"],
        )
        for student in students
    ]
    widths = [
        max(len(headers[index]), *(len(row[index]) for row in rows))
        for index in range(len(headers))
    ]
    print()
    print(" | ".join(value.ljust(widths[i]) for i, value in enumerate(headers)))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(" | ".join(value.ljust(widths[i]) for i, value in enumerate(row)))


def display_class_statistics(students: list[StudentRecord]) -> None:
    if not students:
        print("\nNo student records available for class statistics.")
        return

    highest = max(students, key=lambda student: student["average"])
    lowest = min(students, key=lambda student: student["average"])
    class_average = sum(student["average"] for student in students) / len(students)
    print("\nClass Statistics")
    print(f"Highest average: {highest['average']:.2f} ({highest['name']})")
    print(f"Lowest average:  {lowest['average']:.2f} ({lowest['name']})")
    print(f"Class average:   {class_average:.2f}")


def search_student(students: list[StudentRecord]) -> None:
    if not students:
        print("\nNo student records available to search.")
        return

    name = input("\nEnter a student name to search: ").strip().casefold()
    if not name:
        print("Please enter a name to search for.")
        return
    matches = [
        student for student in students
        if name in student["name"].casefold()
    ]
    if matches:
        display_students(matches)
    else:
        print("No matching students found.")


def load_students() -> list[StudentRecord]:
    students: list[StudentRecord] = []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                if len(fields) != 7:
                    print(f"Skipping invalid record on line {line_number}: expected 7 fields.")
                    continue
                try:
                    scores = [float(value) for value in fields[2:5]]
                    if any(not math.isfinite(score) or not 0 <= score <= 100 for score in scores):
                        raise ValueError("scores must be between 0 and 100")
                    student = make_student(fields[0], fields[1], scores)
                    float(fields[5])
                    if fields[6] not in {"A", "B", "C", "D", "F"}:
                        raise ValueError("invalid letter grade")
                except ValueError as error:
                    print(f"Skipping invalid record on line {line_number}: {error}.")
                    continue
                students.append(student)
    except FileNotFoundError:
        return students
    except OSError as error:
        print(f"Could not load {DATA_FILE}: {error}")
    return students


def save_students(students: list[StudentRecord]) -> bool:
    try:
        with DATA_FILE.open("w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f"{student['name']}|{student['id']}|"
                    f"{student['test1']:.2f}|{student['test2']:.2f}|"
                    f"{student['test3']:.2f}|{student['average']:.2f}|"
                    f"{student['grade']}\n"
                )
    except OSError as error:
        print(f"Could not save {DATA_FILE}: {error}")
        return False
    return True


def read_menu_choice() -> str:
    prompt = "Choose 1-5 or press ESC to exit: "
    if not sys.stdin.isatty():
        return input(prompt).strip()

    print(prompt, end="", flush=True)
    if os.name == "nt":
        import msvcrt

        choice = msvcrt.getwch()
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        old_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setraw(file_descriptor)
            choice = sys.stdin.read(1)
        finally:
            termios.tcsetattr(file_descriptor, termios.TCSADRAIN, old_settings)
    print()
    return choice


def main() -> None:
    students = load_students()
    print(f"Student Grade Calculator - loaded {len(students)} record(s).")
    while True:
        print(
            "\n1. Add student\n"
            "2. Display all students\n"
            "3. Class statistics\n"
            "4. Search by name\n"
            "5. Save records"
        )
        choice = read_menu_choice()
        if choice == "\x1b":
            save_students(students)
            print("Goodbye.")
            return
        if choice == "1":
            add_student(students)
            save_students(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            display_class_statistics(students)
        elif choice == "4":
            search_student(students)
        elif choice == "5":
            if save_students(students):
                print("Student records saved.")
        else:
            print("Invalid option. Choose 1-5 or press ESC to exit.")


if __name__ == "__main__":
    main()
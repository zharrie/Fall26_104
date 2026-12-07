from student import Student, Undergraduate, Graduate
from grade_manager import GradeManager
from exceptions import (
    GradeOutOfRangeError,
    DuplicateStudentIDError,
    StudentNotFoundError
)
from sorter import sort_by_gpa, sort_by_name, sort_by_id
from storage import save_students, load_students
from study_assistant import (
    load_topics,
    retrieve_student_facts,
    build_study_response
)


STUDENT_FILE = "students.json"
TOPICS_FILE = "topics.json"


def get_nonempty_input(prompt):
    while True:
        value = input(prompt).strip()

        if value:
            return value

        print("Input cannot be empty.")


def get_grade():
    while True:
        try:
            grade = float(input("Grade (0-100): "))

            if grade < 0 or grade > 100:
                raise GradeOutOfRangeError(
                    "Grade must be between 0 and 100."
                )

            return grade

        except ValueError:
            print("Please enter a valid number.")

        except GradeOutOfRangeError as error:
            print(error)


def create_student():
    print("\n1. Undergraduate")
    print("2. Graduate")
    print("3. General Student")

    while True:
        choice = input("Choose student type: ").strip()

        if choice in ("1", "2", "3"):
            break

        print("Please enter 1, 2, or 3.")

    name = get_nonempty_input("Name: ")
    student_id = get_nonempty_input("Student ID: ")

    if choice == "1":
        major = get_nonempty_input("Major: ")
        return Undergraduate(name, student_id, major)

    if choice == "2":
        thesis = get_nonempty_input("Thesis topic: ")
        return Graduate(name, student_id, thesis)

    return Student(name, student_id)


def add_student(manager):
    try:
        student = create_student()
        manager.add_student(student)
        save_students(STUDENT_FILE, manager.students)
        print("Student added successfully.")

    except DuplicateStudentIDError as error:
        print(f"Error: {error}")

    except OSError as error:
        print(f"File error: {error}")


def remove_student(manager):
    student_id = get_nonempty_input("Student ID: ")

    try:
        manager.remove_student(student_id)
        save_students(STUDENT_FILE, manager.students)
        print("Student removed.")

    except StudentNotFoundError as error:
        print(f"Error: {error}")

    except OSError as error:
        print(f"File error: {error}")


def add_grade(manager):
    student_id = get_nonempty_input("Student ID: ")

    try:
        student = manager.find_student(student_id)

        course = get_nonempty_input("Course code: ")
        grade = get_grade()
        date = get_nonempty_input("Date (YYYY-MM-DD): ")

        student.add_grade(course, grade, date)

        save_students(STUDENT_FILE, manager.students)

        print("Grade added.")

    except StudentNotFoundError as error:
        print(f"Error: {error}")

    except GradeOutOfRangeError as error:
        print(f"Error: {error}")

    except OSError as error:
        print(f"File error: {error}")


def find_student(manager):
    student_id = get_nonempty_input("Student ID: ")

    try:
        student = manager.find_student(student_id)
        student.display_record()

    except StudentNotFoundError as error:
        print(f"Error: {error}")


def show_class_average(manager):
    average = manager.class_average()

    print(f"Class GPA average: {average:.2f}")


def sort_students(manager):
    print("\n1. GPA")
    print("2. Name")
    print("3. ID")

    choice = input("Sort by: ").strip()

    if choice == "1":
        students = sort_by_gpa(manager.students)
    elif choice == "2":
        students = sort_by_name(manager.students)
    elif choice == "3":
        students = sort_by_id(manager.students)
    else:
        print("Invalid choice.")
        return

    print()

    for student in students:
        print(
            f"{student.student_id:<10} "
            f"{student.name:<25} "
            f"GPA: {student.compute_gpa():.2f}"
        )


def study_assistant(manager):
    student_id = get_nonempty_input("Student ID: ")

    try:
        student = manager.find_student(student_id)

        topics = load_topics(TOPICS_FILE)

        facts = retrieve_student_facts(
            student,
            topics
        )

        print("\nAI Study Support Assistant")
        print("-" * 40)

        response = build_study_response(facts)

        print(response)

    except StudentNotFoundError:
        print(
            "I can't provide a study plan because that "
            "student was not found in the records."
        )

    except OSError as error:
        print(f"File error while loading topics: {error}")

    except KeyError as error:
        print(f"Invalid data format: {error}")


def display_menu():
    print("\n========== Student Record System ==========")
    print("1. Add student")
    print("2. Remove student")
    print("3. Add grade")
    print("4. Find student")
    print("5. Class average")
    print("6. Sort students")
    print("7. AI Study Support Assistant")
    print("8. Save records")
    print("9. Exit")


def main():
    manager = GradeManager()

    # File is the source of truth when the program starts.
    try:
        manager.students = load_students(STUDENT_FILE)
        print(
            f"Loaded {len(manager.students)} student(s) "
            "from disk."
        )

    except FileNotFoundError:
        print(
            "No student database found. "
            "Starting with an empty database."
        )

    except (OSError, ValueError, KeyError) as error:
        print(f"Could not load student database: {error}")

    while True:
        display_menu()

        choice = input("Enter choice: ").strip()

        if choice == "1":
            add_student(manager)

        elif choice == "2":
            remove_student(manager)

        elif choice == "3":
            add_grade(manager)

        elif choice == "4":
            find_student(manager)

        elif choice == "5":
            show_class_average(manager)

        elif choice == "6":
            sort_students(manager)

        elif choice == "7":
            study_assistant(manager)

        elif choice == "8":
            try:
                save_students(
                    STUDENT_FILE,
                    manager.students
                )
                print("Records saved.")

            except OSError as error:
                print(f"File error: {error}")

        elif choice == "9":
            try:
                save_students(
                    STUDENT_FILE,
                    manager.students
                )
                print("Records saved. Goodbye!")
                break

            except OSError as error:
                print(f"Could not save records: {error}")

        else:
            print("Invalid choice. Enter a number from 1 to 9.")


if __name__ == "__main__":
    main()

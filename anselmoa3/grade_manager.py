from exceptions import (
    DuplicateStudentIDError,
    StudentNotFoundError
)

class GradeManager:
    def __init__(self):
        self.students = []

    def add_student(self, student):
        if self.find_student(student.student_id, raise_error=False):
            raise DuplicateStudentIDError(
                f"Student ID {student.student_id} already exists."
            )

        self.students.append(student)

    def remove_student(self, student_id):
        student = self.find_student(student_id)

        self.students.remove(student)

    def find_student(self, student_id, raise_error=True):
        for student in self.students:
            if student.student_id == student_id:
                return student

        if raise_error:
            raise StudentNotFoundError(
                f"Student {student_id} was not found."
            )

        return None

    def class_average(self):
        if not self.students:
            return 0.0

        total = sum(
            student.compute_gpa()
            for student in self.students
        )

        return total / len(self.students)

    def get_all_students(self):
        return self.students
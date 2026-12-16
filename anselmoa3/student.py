from exceptions import GradeOutOfRangeError

class Student:
    def__init__(self, name, student_id):
    self.name = name
    self.student_id = student_id
    self.grades = []

    def add_grade(self, course, grade, date):
        if grade < 0 or grade > 100:
            raise GradeOutOfRangeError(
                "Grade must be between 0 and 100."
            )
        
        self.grades.append({
            "course": course,
            "grade": grade,
            "date": date
        })

    def compute_gpa(self):
        if not self.grades:
            return 0.0

        total = sum(record["grade"] for record in self.grades)
        return total / len(self.grades)

    def display_record(self):
        print(f"\nName: {self.name}")
        print(f"ID: {self.student_id}")
        print(f"Type: {self.__class__.__name__}")

        if not self.grades:
            print("No grades recorded.")
            return
        
        print("Grades:")
        for record in self.grades:
            print(
                f"   {record['course']}: "
                f"{record['grade']:.2f}  "
                f"({record['date']})"
            )
        
        print(f"GPA: {self.compute_gpa():.2f}")
    
    def to_dict(self):
        return {
            "type": "student",
            "name": self.name,
            "student_id": self.student_id,
            "grades": self.grades
        }

class Undergraduate(Student):
    def __init__(self, name, student_id, major):
        super().__init__(name, student_id)
        self.major = major

    def display_record(self):
        super().display_record()
        print(f"Major: {self.major}")

    def to_dict(self):
        data = super().to_dict()
        data["type"] = "undergraduate"
        data["major"] = self.major
        return data

class Graduate(Student):
    def __init__(self, name, student_id, thesis_topic):
        super().__init__(name, student_id)
        self.thesis_topic = thesis_topic

    def compute_gpa(self):
        if not self.grades:
            return 0.0

        total = sum(record["grade"] for record in self.grades)
        return total / len(self.grades)

    def display_record(self):
        super().display_record()
        print(f"Thesis Topic: {self.thesis_topic}")

    def to_dict(self):
        data = super().to_dict()
        data["type"] = "graduate"
        data["thesis_topic"] self.thesis_topic
        return data

    
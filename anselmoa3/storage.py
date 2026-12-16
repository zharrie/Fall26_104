import json

from student import Student, Undergraduate, Graduate

def save_students(filename, students):
    data = [student.to_dict() for student in students]

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

def load_students(filename):
    students = []

    with open(filename, "r", encoding="utf-8") as file:
        data = json.load(file)

    for record in data:
        student_type = record.get("type")

        if student_type == "undergraduate":
            student = Undergraduate(
                record["name"],
                record["student_id"],
                record["major"]
            )
        
        elif student_type == "graduate":
            student = Graduate(
                record["name"],
                record["student_id"],
                record["thesis_topic"]
            )

        else:
            student = Student(
                record["name"],
                record["student_id"]
            )

        for grade in record.get("grades", []):
            student.add_grade(
                grade["course"],
                grade["grade"],
                grade["data"]
            )
        
        students.append(student)

    return students
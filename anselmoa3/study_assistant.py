import json

from exceptions import StudentNotFoundError

def load_topics(filename):
    with open(filename, "r", encoding="utf-8") as file:
        return json.load(file)

def retrieve_student_facts(student, topics):
    gpa = student.compute_gpa()

    if gpa >= 60:
        status = "PASS"
    else:
        status = "FAIL"

    weakest_courses = []

    for grade in student.grades:
        if grade["grade"] < 60:
            weakest_courses.append(grade["course"])

    retrieved_topics = []

    for course in weakest_courses:
        if course in topics:
            retrieved_topics.append({
                "topic_code": course,
                "description": topics[course]["description"],
                "recommended_practice":
                    topics[course]["recommended_practice"]
            })

    return {
        "student_id": student.student_id,
        "name": student.name,
        "gpa": round(gpa, 2),
        "status": status,
        "weakest_courses": weakest_courses,
        "topics": retrieved_topics
    }

def build_study_response(facts):
    if not facts:
        raise StudentNotFoundError(
            "The requested student was not retrieved."
        )

    response = (
        f"{facts['name']} ({facts['student_id']}) has a "
        f"GPA of {facts['gpa']:.2f} and is currently "
        f"{facts['status']}."
    )

    if not facts["weakest_courses"]:
        response += (
            " There are no weak topics indentified from the "
            "retrieved grades. The student is performing "
            "positively across the recorded courses."
        )
        return response

    response += (
        " The weakest recorded courses are: "
        + ", ".join(facts["weakest_courses"])
        + "."
    )

    if facts["topics"]:
        response += " Recommended study areas:"

        for topic in facts["topics"]:
            response += (
                f" {topic['topic_code']}: "
                f"{topic['description']} "
                f"Recommended practice: "
                f"{topic['recommended_practice']}"
            )

    return response
"""Student hierarchy and Python-owned academic calculations."""
from datetime import date
import math
import re
from exceptions import GradeError, InvalidGradeError

def required(value, label):
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > 120:
        raise GradeError(f'{label} must contain 1-120 characters.')
    return value.strip()

def number(value, label, low, high):
    if isinstance(value, bool):
        raise InvalidGradeError(f'{label} must be numeric.')
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise InvalidGradeError(f'{label} must be numeric.') from exc
    if not math.isfinite(result) or not low <= result <= high:
        raise InvalidGradeError(f'{label} must be between {low} and {high}.')
    return result

class Student:
    def __init__(self, student_id, name, grades=None):
        self.student_id = required(student_id, 'ID').upper()
        if not re.fullmatch(r'S-\d{3,6}', self.student_id):
            raise GradeError('ID format: S- followed by 3-6 digits.')
        self.name = required(name, 'Name')
        self.grades = []
        if grades is not None:
            if not isinstance(grades, list):
                raise GradeError('Grades must be a list.')
            for grade in grades:
                if not isinstance(grade, dict):
                    raise GradeError('Each grade must be an object.')
                try:
                    self.add_grade(**grade)
                except TypeError as exc:
                    raise GradeError('Invalid grade fields.') from exc

    def add_grade(self, course, score, credits=3, assessed_on=None):
        course = required(course, 'Course').upper()
        score = number(score, 'Score', 0, 100)
        credits = number(credits, 'Credits', 0.5, 30)
        assessed_on = date.today().isoformat() if assessed_on is None else assessed_on
        try:
            if not isinstance(assessed_on, str) or date.fromisoformat(assessed_on).isoformat() != assessed_on:
                raise ValueError('Use YYYY-MM-DD')
        except (TypeError, ValueError) as exc:
            raise GradeError('Date must be a valid YYYY-MM-DD date.') from exc
        if any(g['course'] == course for g in self.grades):
            raise GradeError('Course already exists; remove its grade before replacing it.')
        self.grades.append(dict(course=course, score=score, credits=credits, assessed_on=assessed_on))

    @staticmethod
    def points(score):
        return 4.0 if score >= 90 else 3.0 if score >= 80 else 2.0 if score >= 70 else 1.0 if score >= 60 else 0.0

    def gpa(self):
        credits = sum(g['credits'] for g in self.grades)
        return round(sum(self.points(g['score']) * g['credits'] for g in self.grades) / credits, 2) if credits else 0.0

    def average(self):
        credits = sum(g['credits'] for g in self.grades)
        return round(sum(g['score'] * g['credits'] for g in self.grades) / credits, 2) if credits else None

    def facts(self):
        weak = [g['course'] for g in self.grades if g['score'] < 70]
        return dict(student_id=self.student_id, name=self.name, kind=type(self).__name__,
                    grades=self.grades, gpa=f'{self.gpa():.2f}', average=self.average(),
                    status=('NO GRADES' if not self.grades else 'PASS' if all(g['score'] >= 60 for g in self.grades) else 'FAIL'),
                    weakest_courses=weak,
                    study_summary=('No grades on file.' if not self.grades else 'Review: ' + ', '.join(weak) if weak else 'No weak topics; all course scores are at least 70.'))

    def summary(self):
        f = self.facts()
        return f"{self.student_id} | {self.name} | GPA {f['gpa']} | Average {f['average']} | {f['status']}"

    def display(self):
        lines = [self.summary()]
        lines += [f"  {g['course']}: {g['score']:g}, credits {g['credits']:g}, {g['assessed_on']}" for g in self.grades]
        return '\n'.join(lines)

    def to_dict(self):
        return dict(student_id=self.student_id, name=self.name, kind=type(self).__name__, grades=self.grades)

class Undergraduate(Student):
    def __init__(self, student_id, name, major, grades=None):
        super().__init__(student_id, name, grades)
        self.major = required(major, 'Major')
    def summary(self):
        return super().summary() + f' | Undergraduate, major: {self.major}'
    def to_dict(self):
        return dict(super().to_dict(), major=self.major)

class Graduate(Student):
    def __init__(self, student_id, name, thesis_topic, grades=None):
        super().__init__(student_id, name, grades)
        self.thesis_topic = required(thesis_topic, 'Thesis topic')
    def summary(self):
        return super().summary() + f' | Graduate, thesis: {self.thesis_topic}'
    def to_dict(self):
        return dict(super().to_dict(), thesis_topic=self.thesis_topic)

def from_dict(record):
    if not isinstance(record, dict):
        raise GradeError('Student record must be an object.')
    values = dict(record)
    kind = values.pop('kind', None)
    cls = {'Student': Student, 'Undergraduate': Undergraduate, 'Graduate': Graduate}.get(kind)
    if cls is None:
        raise GradeError('Unknown student kind.')
    try:
        return cls(**values)
    except TypeError as exc:
        raise GradeError('Missing or unexpected student fields.') from exc

"""Collection operations, transaction-like persistence and reports."""
from pathlib import Path
from copy import deepcopy
from models import from_dict
from exceptions import GradeError, DuplicateStudentError, UnknownStudentError, DataFileError
from file_handler import load_json, save_json
from algorithms import merge_sort

class GradeManager:
    def __init__(self, path):
        self.path = Path(path)
        self.students = {}
        self.writable = False

    def load(self):
        self.writable = False
        records = load_json(self.path)
        if not isinstance(records, list):
            raise DataFileError(f'Invalid data in {self.path}: expected a JSON list.')
        loaded = {}
        try:
            for record in records:
                student = from_dict(record)
                if student.student_id in loaded:
                    raise DuplicateStudentError('Duplicate ID in data file.')
                loaded[student.student_id] = student
        except GradeError as exc:
            raise DataFileError(f'Invalid student data in {self.path}: {exc}') from exc
        self.students, self.writable = loaded, True

    def _commit(self, changed):
        if not self.writable:
            raise DataFileError('Saving disabled until the student file is repaired and reloaded.')
        save_json(self.path, [s.to_dict() for s in changed.values()])
        self.students = changed

    def add(self, student):
        if student.student_id in self.students:
            raise DuplicateStudentError(f'Duplicate ID: {student.student_id}')
        changed = dict(self.students); changed[student.student_id] = deepcopy(student)
        self._commit(changed)

    def find(self, student_id):
        key = student_id.strip().upper()
        if key not in self.students:
            raise UnknownStudentError(f'Unknown student: {key}')
        return self.students[key]

    def remove(self, student_id):
        student = self.find(student_id)
        changed = dict(self.students); del changed[student.student_id]
        self._commit(changed)

    def add_grade(self, student_id, **grade):
        student = deepcopy(self.find(student_id)); student.add_grade(**grade)
        changed = dict(self.students); changed[student.student_id] = student
        self._commit(changed)

    def remove_grade(self, student_id, course):
        student = deepcopy(self.find(student_id))
        remaining = [g for g in student.grades if g['course'] != course.strip().upper()]
        if len(remaining) == len(student.grades):
            raise GradeError('Course not found.')
        student.grades = remaining
        changed = dict(self.students); changed[student.student_id] = student
        self._commit(changed)

    def ordered(self, field='id', reverse=False):
        keys = {'id': lambda s: s.student_id, 'name': lambda s: s.name.casefold(), 'gpa': lambda s: s.gpa()}
        if field not in keys:
            raise GradeError('Sort field must be id, name or gpa.')
        return merge_sort(self.students.values(), key=keys[field], reverse=reverse)

    def class_average(self):
        graded = [s for s in self.students.values() if s.grades]
        if not graded:
            return {'students_with_grades': 0, 'mean_gpa': None, 'mean_score': None}
        return dict(students_with_grades=len(graded), mean_gpa=round(sum(s.gpa() for s in graded)/len(graded),2),
                    mean_score=round(sum(s.average() for s in graded)/len(graded),2))

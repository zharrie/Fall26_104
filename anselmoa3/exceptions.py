class GradeOutOfRangeError(Exception):
    """Raised when a grade is outside the allowed range."""
    pass

class DuplicateStudentIDError(Exception):
    """Raised when a student ID already exists."""
    pass

class StudentNotFoundError(Exception):
    """Raised when a requested student does not exist."""
    pass
class GradeError(ValueError):
    """Base domain validation error."""
class InvalidGradeError(GradeError):
    """A mark or credit value is invalid."""
class DuplicateStudentError(GradeError):
    """Student ID already exists."""
class UnknownStudentError(GradeError):
    """Student ID does not exist."""
class DataFileError(GradeError):
    """A persistence operation failed safely."""

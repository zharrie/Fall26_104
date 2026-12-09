class MalformedRecordError(Exception):
    """Raised when a record in the data file is bad."""


class DuplicateTrackError(Exception):
    """Raised when the same track is added twice."""
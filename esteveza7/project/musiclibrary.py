"""Music library project file layout.

music_library_project/
    main.py             # Menu-driven CLI (no business logic)
    media.py            # Base MediaItem, Song, Podcast, Artist, Album, exceptions
    playlist.py         # Playlist class with duration calculation and duplicate rejection
    library.py          # MusicLibrary class with JSON persistence and partial search
    stats.py            # Hand-written recursive merge sort and library statistics
    llm_client.py       # Local Ollama HTTP client using the standard-library urllib
    rag.py              # Hard filtering, keyword ranking, and offline fallback
    ai_assistant.py     # Main RAG entry point
    data/
        library.json    # 15 fictional tracks with stable track_id values
"""

class LibraryError(Exception):
    """Base exception for music domain errors."""
class DuplicateTrackError(LibraryError):
    """Raised when adding a duplicate track_id to the library or a playlist"""
class MalformedRecordError(LibraryError):
    """Raised when a track record is missing fields or has an invalid duration/value"""

def parse_duration(value):
    """Convert 'mm:ss' text or a positive number of seconds into integer seconds."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        seconds = int(value)
        if seconds <= 0:
            raise MalformedRecordError("Duration must be greater than 0.")
        return seconds
    if isinstance(value, str):
        text = value.strip()
        if text.isdigit():
            seconds = int(text)
            if seconds <= 0:
                raise MalformedRecordError("Duration must be greater than 0.")
            return seconds
        if ":" in text:
            parts = text.split(":")
            if len(parts) != 2:
                raise MalformedRecordError(f"Use mm:ss format, not: {value}")
            try:
                minutes = int(parts[0])
                seconds = int(parts[1])
            except ValueError:
                raise MalformedRecordError(f"Duration must contain numbers: {value}")

            if minutes < 0 or seconds < 0 or seconds >= 60:
                raise MalformedRecordError(f"Invalid minutes or seconds in: {value}")

            total_seconds = (minutes * 60) + seconds
            if total_seconds <= 0:
                raise MalformedRecordError("Duration must be greater than 0.")
            return total_seconds

    raise MalformedRecordError(f"Invalid duration: {value}")


def format_duration(seconds):
    """Turn integer seconds (like 225) back into '3:45' text."""
    minutes = seconds // 60
    remaining_seconds = seconds % 60
    return f"{minutes}:{remaining_seconds:02d}"


class Artist:
    """Stores an artist's name (used inside Song via composition)."""

    def __init__(self, name):
        clean_name = str(name).strip()
        if not clean_name:
            raise MalformedRecordError("Artist name cannot be empty.")
        self.name = clean_name

    def __str__(self):
        return self.name


class Album:
    """Stores an album title and release year (used inside song via composition)."""

    def __init__(self, title, year):
        clean_title = str(title).strip()
        if not clean_title:
            raise MalformedRecordError("Album title cannot be empty")
        
    
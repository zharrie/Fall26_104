class LibraryError(Exception):
    """Base exception for music library errors."""

class DuplicateTrackError(LibraryError):
    """Raised when adding a duplicate track_id."""

class MalformedRecordError(LibraryError):
    """Raised when a track has missing fields or an invalid duration."""


def parse_duration(value):
    """Convert 'mm:ss' text or a positive number of seconds into integer seconds."""
    if isinstance(value, bool):
        raise MalformedRecordError("Duration cannot be a boolean.")

    text = str(value).strip()
    if ":" in text:
        parts = text.split(":")
        if len(parts) != 2:
            raise MalformedRecordError(f"Use mm:ss format, got: {value}")
        try:
            minutes = int(parts[0])
            seconds = int(parts[1])
        except ValueError:
            raise MalformedRecordError(f"Duration must be numbers, got: {value}")
        if minutes < 0 or seconds < 0 or seconds >= 60:
            raise MalformedRecordError(f"Invalid minutes/seconds in: {value}")
        total = (minutes * 60) + seconds
    else:
        try:
            total = int(float(text))
        except ValueError:
            raise MalformedRecordError(f"Invalid duration: {value}")

    if total <= 0:
        raise MalformedRecordError("Duration must be greater than 0.")
    return total


def format_duration(seconds):
    """Convert integer seconds (like 225) back into '3:45' text."""
    minutes = int(seconds) // 60
    leftover = int(seconds) % 60
    return f"{minutes}:{leftover:02d}"


class Artist:
    def __init__(self, name):
        clean = str(name).strip()
        if not clean:
            raise MalformedRecordError("Artist name cannot be empty.")
        self.name = clean


class Album:
    def __init__(self, title, year):
        clean = str(title).strip()
        if not clean:
            raise MalformedRecordError("Album title cannot be empty.")
        self.title = clean
        try:
            self.year = int(year)
        except ValueError:
            raise MalformedRecordError(f"Year must be a number, got: {year}")


class MediaItem:
    def __init__(self, track_id, title, duration, play_count=0, tags=None):
        self.track_id = str(track_id).strip()
        self.title = str(title).strip()
        if not self.track_id or not self.title:
            raise MalformedRecordError("Track ID and Title cannot be empty.")

        self.duration = parse_duration(duration)
        self.play_count = int(play_count)
        self.tags = list(tags) if tags else []

    def summary(self):
        return f"[{self.track_id}] {self.title} ({format_duration(self.duration)}) | Plays: {self.play_count}"

    def to_dict(self):
        return {
            "track_id": self.track_id,
            "type": "media",
            "title": self.title,
            "duration": self.duration,
            "play_count": self.play_count,
            "tags": self.tags,
        }


class Song(MediaItem):
    def __init__(self, track_id, title, duration, artist, album, genre, year, play_count=0, tags=None):
        super().__init__(track_id, title, duration, play_count, tags)
        self.artist = artist if isinstance(artist, Artist) else Artist(artist)
        self.album = album if isinstance(album, Album) else Album(album, year)
        self.genre = str(genre).strip()
        self.year = self.album.year
        if not self.genre:
            raise MalformedRecordError("Genre cannot be empty.")

    def summary(self):
        return (
            f"[{self.track_id}] {self.title} by {self.artist.name} "
            f"({self.album.title}, {self.year}) [{self.genre}] - {format_duration(self.duration)} | Plays: {self.play_count}"
        )

    def to_dict(self):
        data = super().to_dict()
        data["type"] = "song"
        data["artist"] = self.artist.name
        data["album"] = self.album.title
        data["genre"] = self.genre
        data["year"] = self.year
        return data


class Podcast(MediaItem):
    def __init__(self, track_id, title, duration, show, episode, narrator, play_count=0, tags=None):
        super().__init__(track_id, title, duration, play_count, tags)
        self.show = str(show).strip()
        self.episode = int(episode)
        self.narrator = str(narrator).strip()
        if not self.show or not self.narrator:
            raise MalformedRecordError("Show and Narrator cannot be empty.")

    def summary(self):
        return (
            f"[{self.track_id}] {self.show} Ep.{self.episode}: {self.title} "
            f"(Host: {self.narrator}) - {format_duration(self.duration)} | Plays: {self.play_count}"
        )

    def to_dict(self):
        data = super().to_dict()
        data["type"] = "podcast"
        data["show"] = self.show
        data["episode"] = self.episode
        data["narrator"] = self.narrator
        return data

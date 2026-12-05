import json
from pathlib import Path

if __package__:
    from .media import DuplicateTrackError, MalformedRecordError, Podcast, Song
else:
    from media import DuplicateTrackError, MalformedRecordError, Podcast, Song

DATA_FILE = Path(__file__).parent / "data" / "library.json"


class MusicLibrary:
    def __init__(self, filepath=DATA_FILE):
        self.filepath = Path(filepath)
        self.items = []

    def load(self):
        self.items = []
        try:
            with open(self.filepath, "r", encoding="utf-8") as file:
                records = json.load(file)
        except FileNotFoundError:
            print(f"[notice] File not found: {self.filepath}. Starting with an empty library.")
            return
        except PermissionError:
            print(f"[error] Permission denied reading: {self.filepath}")
            return
        except json.JSONDecodeError as error:
            print(f"[error] Corrupt JSON in {self.filepath} (line {error.lineno}): {error.msg}")
            return

        for rec in records:
            try:
                item = self._make_item(rec)
                self.add_item(item, auto_save=False)
            except (MalformedRecordError, DuplicateTrackError, KeyError, ValueError) as error:
                print(f"[warning] Skipping bad record: {error}")

    def save(self):
        try:
            self.filepath.parent.mkdir(parents=True, exist_ok=True)
            data_list = [item.to_dict() for item in self.items]
            with open(self.filepath, "w", encoding="utf-8") as file:
                json.dump(data_list, file, indent=2)
        except PermissionError:
            print(f"[error] Permission denied writing: {self.filepath}")

    def _make_item(self, rec):
        media_type = str(rec.get("type", "song")).lower()
        if media_type == "podcast":
            return Podcast(
                rec["track_id"], rec["title"], rec["duration"],
                rec["show"], rec["episode"], rec["narrator"],
                rec.get("play_count", 0), rec.get("tags", [])
            )
        return Song(
            rec["track_id"], rec["title"], rec["duration"],
            rec["artist"], rec["album"], rec["genre"], rec["year"],
            rec.get("play_count", 0), rec.get("tags", [])
        )

    def add_item(self, item, auto_save=True):
        if self.get_by_id(item.track_id) is not None:
            raise DuplicateTrackError(f"Track ID '{item.track_id}' already exists.")
        self.items.append(item)
        if auto_save:
            self.save()

    def get_by_id(self, track_id):
        target = track_id.strip().lower()
        for item in self.items:
            if item.track_id.lower() == target:
                return item
        return None

    def search(self, field, query):
        q = query.strip().lower()
        results = []
        for item in self.items:
            if field == "title" and q in item.title.lower():
                results.append(item)
            elif field == "artist" and isinstance(item, Song) and q in item.artist.name.lower():
                results.append(item)
            elif field == "album" and isinstance(item, Song) and q in item.album.title.lower():
                results.append(item)
            elif field == "genre" and isinstance(item, Song) and q in item.genre.lower():
                results.append(item)
            elif field == "year" and isinstance(item, Song) and q in str(item.year):
                results.append(item)
        return results

    def as_dicts(self):
        return [item.to_dict() for item in self.items]

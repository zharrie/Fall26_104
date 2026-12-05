if __package__:
    from .media import DuplicateTrackError, format_duration
else:
    from media import DuplicateTrackError, format_duration


class Playlist:
    def __init__(self, name):
        self.name = name.strip() if name and name.strip() else "Untitled Playlist"
        self.items = []

    def add_item(self, item):
        for existing in self.items:
            if existing.track_id == item.track_id:
                raise DuplicateTrackError(f"Track '{item.track_id}' is already in '{self.name}'.")
        self.items.append(item)

    def remove_item(self, track_id):
        target = track_id.strip().lower()
        for index, item in enumerate(self.items):
            if item.track_id.lower() == target:
                return self.items.pop(index)
        return None

    def total_duration_seconds(self):
        total = 0
        for item in self.items:
            total += item.duration
        return total

    def display(self):
        total_text = format_duration(self.total_duration_seconds())
        lines = [f"\n=== Playlist: {self.name} ({len(self.items)} tracks | Total: {total_text}) ==="]
        if not self.items:
            lines.append("  (Playlist is empty)")
        else:
            for number, item in enumerate(self.items, start=1):
                lines.append(f"  {number}. {item.summary()}")
        return "\n".join(lines)

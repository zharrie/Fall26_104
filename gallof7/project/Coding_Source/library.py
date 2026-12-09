import json                     #brings json file into this file
from pathlib import Path        #allows for this files to be found
from Media_source import Song, podcast #allows for Media_source (classes) to be found! the magic
from exceptions import MalformedRecordError, DuplicateTrackError
# The location of library.json: the "data" folder next to this file
DATA_FILE = Path(__file__).parent / "Data_Storage" / "Library.json"


class MusicLibrary:
    def __init__(self):
        self.items = []              # starts empty; every song and podcast goes in this list

    # Step 2: read the file and turn each record into a Song or Podcast
    def load(self):
        self.items = []                           # start empty, so a failed load never crashes
        try:
            file = open(DATA_FILE, "r")
            records = json.load(file)
            file.close()
        except FileNotFoundError:
            print("Could not find the data file:", DATA_FILE.name)
            return
        except json.JSONDecodeError:
            print("The data file", DATA_FILE.name, "is damaged (a comma or bracket is missing).")
            return
        except PermissionError:
            print("No permission to open the data file:", DATA_FILE.name)
            return

        for record in records:
            try:
                if record["type"] == "song":
                    new_song = Song(record["track_id"], record["title"], record["duration"],
                                    record["artist"], record["album"], record["genre"],
                                    record["year"], record["play_count"], record["tags"])
                    self.items.append(new_song)
                elif record["type"] == "podcast":
                    new_podcast = podcast(record["track_id"], record["title"], record["duration"],
                                          record["show"], record["episode"], record["narrator"],
                                          record["play_count"], record["tags"])
                    self.items.append(new_podcast)
                else:
                    raise MalformedRecordError("unknown type")
            except KeyError:
                print("Skipped a record that is missing a field.")
            except MalformedRecordError:
                print("Skipped a record with an unknown type.")

    def save(self):
        records = []
        for item in self.items:
            records.append(item.to_dict())
        try:
            file = open(DATA_FILE, "w")
        except PermissionError:
            print("No permission to save the data file.")
            return
        file.write("[\n")
        for number in range(len(records)):
            line = json.dumps(records[number])
            if number < len(records) - 1:
                line = line + ","
            file.write("  " + line + "\n")
        file.write("]\n")
        file.close()

    def add_track(self, item):
        for existing in self.items:
            if existing.track_id == item.track_id:
                raise DuplicateTrackError("Track ID " + item.track_id + " is already in the library.")
        self.items.append(item)

    def show_all(self):
        for item in self.items:
            print(item.display())

    def search(self, text):
        text = text.lower()
        results = []
        for item in self.items:
            all_text = ""
            for value in item.to_dict().values():
                all_text = all_text + " " + str(value).lower()
            if text in all_text:
                results.append(item)
        return results
#stats
    def most_played(self):
        if len(self.items) ==0:
            return None
        best= self.items[0]
        for item in self.items:
            if item.play_count > best.play_count:
                best=item
        return best

    def longest(self):
        if len(self.items)== 0:
            return None
        best = self.items[0]
        for item in self.items:
            if item.duration > best.duration:
                best = item
        return best

    def total_seconds(self):
        total=0
        for item in self.items:
            total = total + item.duration
        return total

    def genre_count(self):
        counts= {}
        for item in self.items:
            if isinstance(item,Song):
                if item.genre in counts:
                    counts[item.genre]= counts[item.genre] + 1
                else:
                    counts[item.genre] =1

        return counts       
if __name__ == "__main__":
    library = MusicLibrary()
    library.load()
    print("Loaded:", len(library.items))

    print("--- search rock ---")
    for item in library.search("rock"):
        print(item.display())

    print("--- statistics ---")
    print("Most played:", library.most_played().display())
    print("Longest:", library.longest().display())
    print("Total minutes:", library.total_seconds() // 60)
    print("Genres:", library.genre_count())

    new_song = Song("T-016", "Test Song", 180, "Test Artist", "Test Album", "pop", 2024, 0, ["test"])
    library.add_track(new_song)
    print("After add:", len(library.items))
    library.save()

    check = MusicLibrary()
    check.load()
    print("Reloaded:", len(check.items))

    library.items.remove(new_song)
    library.save()
    print("Test song removed, file saved")
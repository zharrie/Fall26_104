import json                     #brings json the file
from pathlib import Path        #allows for this files to be found
from Media_source import Song, podcast #allows for Media_source (classes) to be found! the magic
from exceptions import MalformedRecordError, DuplicateTrackError
# The location of library.json: the "Data_Storage" folder next to this file
DATA_FILE = Path(__file__).parent / "Data_Storage" / "Library.json"


class MusicLibrary:
    def __init__(self):
        self.items = []       # starts empty; every song and podcast goes in this list

    # Step 2: read the file and turn each record into a Song or Podcast
    def load(self):
        self.items = []  #container/place holder for song/podcast from the library                          # start empty, so a failed load never crashes
        try:
            file = open(DATA_FILE, "r")# opens library to read it. 
            records = json.load(file)#read all song or podcast
            file.close()#closes the file
        except FileNotFoundError:  #exception -occurs if library is not found
            print("Could not find the data file:", DATA_FILE.name)
            return
        except json.JSONDecodeError:#to prevent a incorrect format in Json to be printed out-wrong format
            print("The data file", DATA_FILE.name, "is damaged (a comma or bracket is missing).")
            return
        except PermissionError: #in the rare case. A protective measure to only grab what it is meant to. Ran into some issues before
            print("No permission to open the data file:", DATA_FILE.name)
            return

        for record in records: # for loop, how to go over all values in dictionary
            try:
                if record["type"] == "song":#when the record being asked matches the key, it will grab the song and grab all its self in the class.
                    new_song = Song(record["track_id"], record["title"], record["duration"],
                                    record["artist"], record["album"], record["genre"],
                                    record["year"], record["play_count"], record["tags"])
                    self.items.append(new_song)
                elif record["type"] == "podcast":#same as song, but will work for podcast only
                    new_podcast = podcast(record["track_id"], record["title"], record["duration"],
                                          record["show"], record["episode"], record["narrator"],
                                          record["play_count"], record["tags"])
                    self.items.append(new_podcast)
                else:
                    raise MalformedRecordError("unknown type")#program moves to this if it doesn't see a song or podcast. Allow the program to slow smoothly
            except KeyError:
                print("Skipped a record that is missing a field.")
            except MalformedRecordError:
                print("Skipped a record with an unknown type.")

    def save(self):# keep Json list when Load occurs
        records = []
        for item in self.items:
            records.append(item.to_dict())
        try:
            file = open(DATA_FILE, "w")#open file to add/write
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

    def add_track(self, item): #prevent duplicates, will go over items
        for existing in self.items:
            if existing.track_id == item.track_id:
                raise DuplicateTrackError("Track ID " + item.track_id + " is already in the library.")
        self.items.append(item)

    def show_all(self): #print function for selected media. Will show name, creator, duration, etc
        for item in self.items:
            print(item.display())

    def search(self, text): #a function to work similar to google or autocorrect, still read partial words or captalization
        text = text.lower()
        results = []
        for item in self.items:
            all_text = ""
            for value in item.to_dict().values():
                all_text = all_text + " " + str(value).lower()
            if text in all_text:
                results.append(item)
        return results
#stats section
    def most_played(self):
        if len(self.items) ==0:
            return None#allow the program continue to run
        best= self.items[0] #prestarter before the loop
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

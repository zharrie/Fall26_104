import json
from media import Song

#inherits from python's built in exception class
class DuplicateItemError(Exception):
    pass


class InvalidItemError(Exception):
    pass
#just like a plass holder not currently doign anything
#parses the duration input by the user and converts it to seconds but also allows them to either input mm:ss
def parse_duration(text):
    try:
        if ":" in text:
            minutes, seconds = text.split(":")
            minutes = int(minutes)
            seconds = int(seconds)
# seperating the minutes and seconds and converting them to integers
            if minutes < 0 or seconds < 0 or seconds >= 60:
                raise ValueError()

            total = minutes * 60 + seconds
        else:
            total = int(text)
#doing calculations to convert the minutes to seconds and adding them to the seconds
        if total <= 0:
            raise ValueError()

        return total

    except ValueError:
        raise InvalidItemError("Invalid duration")
# stops from stopping the code but lets user try again
# Class in charge of managing the music library, including loading and saving data, adding items, searching, and displaying statistics.
class MusicLibrary:
    def __init__(self, file_name):
        self.file_name = file_name
        self.items = []

    def load(self):
        try:
            with open(self.file_name, "r") as file:
                records = json.load(file)
# opens and read the json file
            self.items = []
            # emplty lis that will store the media objects
            # creates objects using the classes in media.py
            for record in records:
                if record["type"] == "Song":
                    item = Song(record["item_id"], record["title"],
                                record["duration"], record["play_count"],
                                record["artist"], record["album"],
                                record["genre"], record["year"],
                                record["mood"])
                else:
            #checked if it was a song
                    continue
                    # if not it will skip it
                self.items.append(item)

        except FileNotFoundError:
            print("Music library file not found")
            self.items = []

        except json.JSONDecodeError:
            print("Invalid JSON file")
            self.items = []

        except PermissionError:
            print("Permission denied")
            self.items = []

        except (KeyError, TypeError, ValueError):
            print("Invalid music record")
            self.items = []
            #Takes care of missing files
    def save(self):
        records = []
# concerts the object back into dictionary and saves it 
        for item in self.items:
            record = {
                "type": item.get_type(),
                "item_id": item.item_id,
                "title": item.title,
                "duration": item.duration,
                "play_count": item.play_count
            }

            if isinstance(item, Song):
                record["artist"] = item.artist
                record["album"] = item.album
                record["genre"] = item.genre
                record["year"] = item.year
                record["mood"] = item.mood
            #checks which class the current object belongs to
    

            records.append(record)

        try:
            with open(self.file_name, "w") as file:
                json.dump(records, file, indent=4)
  # indent=4 makes the json file more readable and the dump is saving the records to the file
        except PermissionError:
            print("Permission denied")

        except FileNotFoundError:
            print("Data folder not found")
    #validates the duration and play count
    def add_item(self, item):
        if item.duration <= 0 or item.play_count < 0:
            raise InvalidItemError("Invalid duration or play count")

        for old_item in self.items:
            if old_item.item_id == item.item_id:
                raise DuplicateItemError("Item ID already exists")
        #Checking for duplications 
        self.items.append(item)
        self.save()

    def search_title(self, search_text):
        matches = []
        for item in self.items:
            if search_text.lower() in item.title.lower():
                matches.append(item)
        return matches

    def search_songs(self, genre="", year_text="", artist="", album=""):
        matches = []

        for item in self.items:
            if isinstance(item, Song):
                if genre.lower() not in item.genre.lower():
                    continue
                if artist.lower() not in item.artist.lower():
                    continue
                if album.lower() not in item.album.lower():
                    continue
                if year_text not in str(item.year):
                    continue
# continue skips the current song if it does not match search
                matches.append(item)

        return matches

    def get_songs(self):
        songs = []
        for item in self.items:
            if isinstance(item, Song):
                songs.append(item)
        return songs

    def show_statistics(self):
        songs = self.get_songs()
        total_seconds = 0
        total_plays = 0
        genre_counts = {}
#calculates total listening time and play count
        if len(songs) == 0:
            print("No songs in library")
            return

        most_played = songs[0]
        longest = songs[0]

        for song in songs:
            total_seconds += song.duration * song.play_count
            total_plays += song.play_count

            if song.play_count > most_played.play_count:
                most_played = song

            if song.duration > longest.duration:
                longest = song

            if song.genre in genre_counts:
                genre_counts[song.genre] += 1
            else:
                genre_counts[song.genre] = 1

        print("Number of songs:", len(songs))
        print("Most played:", most_played.title)
        print("Longest song:", longest.title)
        print("Total listening time:", total_seconds, "seconds")
        print("Total plays:", total_plays)
        print("Songs by genre:")

        for genre in genre_counts:
            print(genre, genre_counts[genre])
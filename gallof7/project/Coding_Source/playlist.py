from exceptions import DuplicateTrackError
class Playlist:
    def __init__(self, name):
        self.name = name                      # the playlist's name, like "Workout"
        self.items = []                       # the songs and podcasts in this playlist

    # Add a track, but refuse if its ID is already in the playlist
    def add(self, item):
        for existing in self.items:
            if existing.track_id == item.track_id:
                raise DuplicateTrackError(item.title + " is already in the playlist.")
        self.items.append(item)
    # Remove a track by its ID
    def remove(self, track_id):
        for item in self.items:
            if item.track_id == track_id:
                self.items.remove(item)
                return True                   # removed
        return False                          # that ID was not in the playlist

    # Add up every length, in seconds
    def total_seconds(self):
        total = 0
        for item in self.items:
            total = total + item.duration
        return total

    # Show the total as minutes:seconds, like 6:05
    def total_text(self):
        minutes = self.total_seconds() // 60
        seconds = self.total_seconds() % 60
        if seconds < 10:
            return str(minutes) + ":0" + str(seconds)
        return str(minutes) + ":" + str(seconds)

    # Print the playlist with numbers
    def show(self):
        print("Playlist:", self.name)
        number = 1
        for item in self.items:
            print(str(number) + ". " + item.display())
            number = number + 1


if __name__ == "__main__":
    from library import MusicLibrary
    library = MusicLibrary()
    library.load()

    workout = Playlist("Workout")
    workout.add(library.items[0])
    workout.add(library.items[9])
    try:
        workout.add(library.items[0])             # a duplicate, so this should raise the error
    except DuplicateTrackError as error:
        print("Caught:", error)
    workout.show()
    print("Total:", workout.total_text())
    print(workout.remove("T-010"))
    print("Tracks left:", len(workout.items))
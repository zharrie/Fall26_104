from exceptions import DuplicateTrackError  #a must to allow program to continue to run
class Playlist:
    def __init__(self, name):
        self.name = name                      # the playlist's name
        self.items = []                       # the list to hold all songs and podcast into the playlist

    # Add a track, but refuse if its ID is already in the playlist
    def add(self, item):
        for existing in self.items:
            if existing.track_id == item.track_id:   #check for matches media in container vs one that is selected
                raise DuplicateTrackError(item.title + " is already in the playlist.")
        self.items.append(item)
    # Remove a track by its ID, why I used ID
    def remove(self, track_id):
        for item in self.items:
            if item.track_id == track_id:
                self.items.remove(item)
                return True                   # removed
        return False                          # that ID was not in the playlist

    # Add up every length, in seconds
    def total_seconds(self): #to get the raw seconds of all items in the playlist
        total = 0
        for item in self.items:
            total = total + item.duration
        return total

    # Show the total as minutes:seconds, like 6:05
    def total_text(self):# then to convert total(second) into min:secs
        minutes = self.total_seconds() // 60
        seconds = self.total_seconds() % 60
        if seconds < 10: # prevent leading zeros, which was a last min problem
            return str(minutes) + ":0" + str(seconds)
        return str(minutes) + ":" + str(seconds)

    # Print the playlist with numbers
    def show(self):
        print("Playlist:", self.name)
        number = 1
        for item in self.items:
            print(str(number) + ". " + item.display())
            number = number + 1



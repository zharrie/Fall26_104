import json

#manages the playlist and saves it
class Playlist:
    def __init__(self, name):
        self.name = name
        self.songs = []
# list of songs per playlist
    def add_song(self, song):
        for old_song in self.songs:
            if old_song.item_id == song.item_id:
                print("Song is already in the playlist")
                return
        self.songs.append(song)
        print("Song added")
# checking if already added in the playist before
    def total_duration(self):
        total = 0
        for song in self.songs:
            total += song.duration
        return total
# adding total duration of all the songs in the playlist
    def display(self):
        print("\nPlaylist:", self.name)

        if len(self.songs) == 0:
            print("Playlist is empty")

        for song in self.songs:
            # uses display from media.py
            print(song.display())

        print("Total duration:", self.total_duration(), "seconds")

    def save(self):
        track_ids = []
        for song in self.songs:
            track_ids.append(song.item_id)
# just storing the song id instead of everything with song
        playlist = {"name": self.name, "track_ids": track_ids}

        try:
            with open("data/playlist.json", "w") as file:
                json.dump(playlist, file, indent=4)
            print("Playlist saved")
            #saving the playlist to a json file
        except OSError:
            print("Could not save playlist")
            # error if operating system error or connection
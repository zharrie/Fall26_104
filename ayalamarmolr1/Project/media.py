class MediaItem:
    def __init__(self, item_id, title, duration, play_count):
        self.item_id = item_id
        self.title = title
        self.duration = duration
        self.play_count = play_count
# the parent class
# automatically runs when a new object is created
    def display(self):
        return f"{self.item_id} | {self.title} | {self.duration} seconds"
#returning formaatted string containg the media 
    def get_type(self):
        return "Media"

# child class using mediaItem as a parent class
class Song(MediaItem):
    def __init__(self, item_id, title, duration, play_count,
                 artist, album, genre, year, mood):
        super().__init__(item_id, title, duration, play_count)
        self.artist = artist
        self.album = album
        self.genre = genre
        self.year = year
        self.mood = mood
# nore attributes that are specific to the song 
# the super is calling the class init to method to use its atrributes
    def display(self):
        return (f"{self.item_id} | {self.title} - {self.artist} | "
                f"Album: {self.album} | {self.genre} | "
                f"{self.duration} seconds | {self.mood}")

    def get_type(self):
        return "Song"
#overrides the parent display method to display the song attributes
   

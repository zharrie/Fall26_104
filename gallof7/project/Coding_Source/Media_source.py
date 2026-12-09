def media_duration(value):  #the math operator to convert min:sec into raw seconds
    text= str(value)
    if ":" in text:
        minutes, seconds = text.split(":")
        return int(minutes) * 60 + int(seconds)
    return int(text)

class Media_type: #The parent class, for song and podcast to inherient from 
    kind = "item"

    def __init__(self, track_id, title, duration, play_count=0, tags=None):  #parameters for songs
        self.track_id=track_id
        self.title= title
        self.duration= media_duration(duration)
        self.play_count= play_count
        self.tags= tags or []

    def duration_text(self): #converts seconds into min:secs
        minutes, seconds = divmod(self.duration,60)
        return f"{minutes}:{seconds:02d}"

    def display(self):
        return f"[{self.track_id}] {self.title} ({self.duration_text()})" #allow for display for a selected song
    

    def to_dict(self):  #Dict of song(self) to type. Only because JSON can't save info/objects which is weird
        data=dict(vars(self))
        data["type"] = self.kind
        return data

class Song(Media_type): # inherited from Media_type + adding song parameters)
    kind= "song"

    def __init__(self, track_id, title, duration, artist, album, genre, year, play_count=0, tags=None):
        super().__init__(track_id, title, duration, play_count, tags)
        self.artist = artist
        self.album= album
        self.genre= genre
        self.year = year

    def display(self):
        return(f"[{self.track_id}] { self.title} by {self.artist} - "
               f"{self.genre}, {self.year} ({self.duration_text()})")


class podcast(Media_type):# inherited from Media_type + adding podcast parameters
    kind= "podcast"

    def __init__(self, track_id, title, duration, show, episode, narrator, play_count =0, tags=None):
        super().__init__(track_id, title, duration, play_count, tags)
        self.show= show
        self.episode= episode
        self.narrator= narrator

    def display(self):
        return(f"[{self.track_id}] {self.show} - Ep. {self.episode}:" 
               f"{self.title} ({self.duration_text()})")


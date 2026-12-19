# MovieMatch - Movie classes

class Movie:
    def __init__(self, movie_id, title, year, genre, description):
        self.movie_id = movie_id
        self.title = title
        self.year = year
        self.genre = genre
        self.description = description

    def display(self):
        return f"[{self.movie_id}] {self.title} ({self.year}) - {self.genre}"


class AnimatedMovie(Movie):
    def __init__(self, movie_id, title, year, genre, description):
        super().__init__(movie_id, title, year, genre, description)
        self.animation = True

    def display(self):
        return super().display() + " | Animated Movie"


class LiveActionMovie(Movie):
    def __init__(self, movie_id, title, year, genre, description):
        super().__init__(movie_id, title, year, genre, description)
        self.animation = False

    def display(self):
        return super().display() + " | Live Action Movie"
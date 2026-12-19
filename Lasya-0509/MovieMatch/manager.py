import csv
import json
from pathlib import Path
from models import AnimatedMovie, LiveActionMovie

DATA = Path(__file__).parent / "data"
MOVIES_FILE = DATA / "movies.csv"
WATCHLIST_FILE = DATA / "watchlist.json"


class MovieNotFoundError(Exception):
    pass


def load_movies():
    movies = []

    try:
        with open(MOVIES_FILE, encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)

            for row in reader:
                movie_id = row["movie_id"]

                movie_class = (
                    AnimatedMovie
                    if "animation" in row["genre"].lower()
                    else LiveActionMovie
                )

                movie = movie_class(
                    movie_id,
                    row["title"],
                    int(row["year"]),
                    row["genre"],
                    row["description"]
                )

                movies.append(movie)

    except FileNotFoundError:
        print("Error: data/movies.csv was not found.")

    except PermissionError:
        print("Permission denied: movies.csv")

    except (ValueError, KeyError, csv.Error) as error:
        print("Invalid movie data:", error)

    return movies


def load_watchlist():
    try:
        with open(WATCHLIST_FILE, encoding="utf-8") as file:
            data = json.load(file)

            if not isinstance(data, list):
                raise ValueError("Invalid watchlist format.")

            return data

    except FileNotFoundError:
        return []

    except (json.JSONDecodeError, PermissionError, ValueError) as error:
        print("Watchlist error:", error)
        return []


def save_watchlist(watchlist):
    with open(WATCHLIST_FILE, "w", encoding="utf-8") as file:
        json.dump(watchlist, file, indent=4)


def add_to_watchlist(movie_id, movies):
    for movie in movies:
        if movie.movie_id == movie_id.upper():
            watchlist = load_watchlist()

            if movie.movie_id in watchlist:
                return "Movie is already in your watchlist."

            watchlist.append(movie.movie_id)
            save_watchlist(watchlist)

            return f"{movie.title} added to your watchlist!"

    raise MovieNotFoundError("Movie ID not found.")
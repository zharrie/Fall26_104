from manager import (
    load_movies,
    load_watchlist,
    add_to_watchlist,
    MovieNotFoundError
)

from algorithms import merge_sort
from ai_assistant import ask


def main():

    movies = load_movies()

    print("\nWelcome to MovieMatch!")
    print("AI-Powered Movie Recommendation System")
    print(f"Movies loaded: {len(movies)}")

    while True:

        print("\n========== MOVIEMATCH ==========")
        print("1. View all movies")
        print("2. Search movies by genre")
        print("3. Sort movies by release year")
        print("4. AI movie recommendation")
        print("5. Add movie to watchlist")
        print("6. View saved watchlist")
        print("7. Exit")
        print("================================")

        choice = input("Enter your choice: ").strip()

        if choice == "1":

            for movie in movies:
                print(movie.display())

        elif choice == "2":

            genre = input("Enter genre: ").strip().lower()

            if not genre:
                print("Please enter a genre.")
                continue

            found = False

            for movie in movies:
                if genre in movie.genre.lower():
                    print(movie.display())
                    found = True

            if not found:
                print("No movies found for this genre.")

        elif choice == "3":

            sorted_movies = merge_sort(movies)

            for movie in sorted_movies:
                print(movie.display())

        elif choice == "4":

            question = input(
                "What kind of movie would you like to watch? "
            )

            if not question.strip():
                print("Please enter a movie preference.")
                continue

            print("\nFinding your recommendations...\n")
            print(ask(question, movies))

        elif choice == "5":

            movie_id = input("Enter movie ID: ").strip()

            try:
                print(add_to_watchlist(movie_id, movies))

            except MovieNotFoundError as error:
                print(error)

            except (PermissionError, OSError) as error:
                print("Unable to save watchlist:", error)

        elif choice == "6":

            watchlist = load_watchlist()

            if not watchlist:
                print("Your watchlist is empty.")

            else:
                print("\nYour saved watchlist:")

                for movie in movies:
                    if movie.movie_id in watchlist:
                        print(movie.display())

        elif choice == "7":

            print("Thank you for using MovieMatch!")
            break

        else:

            print("Invalid choice. Enter a number from 1 to 7.")


if __name__ == "__main__":
    main()
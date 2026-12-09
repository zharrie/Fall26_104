from library import MusicLibrary
from playlist import Playlist
from algorithms import quick_sort
from Media_source import Song              #imports all the file created before. Brings everything together
from exceptions import DuplicateTrackError
from ai_assistant import ask


def show_menu():  #def to the user interface. What the user will interact with. 
    print()
    print("===== MUSIC LIBRARY =====")
    print("1. Show all tracks")
    print("2. Search")
    print("3. Sort tracks")
    print("4. Statistics")
    print("5. Add a song")
    print("6. Playlist")
    print("7. Ask the AI assistant")
    print("8. Save and quit")


# this function clears if someone writes nothing.
def ask_text(question):
    while True:
        answer = input(question).strip()
        if answer != "":
            return answer
        print("Please type something.")


# function to tell the user to type a integer, not a float or string. 
def ask_number(question):
    while True:
        try:
            return int(input(question))
        except ValueError:
            print("Please type a whole number, like 2020.")


# Keeps asking until the user types a length like 3:45, then returns seconds
def ask_length():
    while True:
        text = input("Length (like 3:45): ").strip()
        if ":" not in text:
            print("Please use the form 3:45.")
            continue
        parts = text.split(":")
        try:
            minutes = int(parts[0])
            seconds = int(parts[1])
        except ValueError:
            print("Please use numbers, like 3:45.")
            continue
        if seconds > 59 or minutes < 0 or minutes * 60 + seconds == 0:
            print("Seconds must be 0 to 59 and the length must be above 0.")
            continue
        return minutes * 60 + seconds


# Able to find an item with track the user types in. 
def find_item(library, track_id):
    for item in library.items:
        if item.track_id.lower() == track_id.lower():
            return item
    return None

#
def do_search(library):
    text = ask_text("Search for: ")
    results = library.search(text)
    if len(results) == 0:
        print("No matches found.")
    for item in results:
        print(item.display())


def do_sort(library):
    print("Sort by: 1) title  2) duration  3) play count")
    choice = input("Choose 1-3: ").strip()
    if choice == "1":
        field = "title"
    elif choice == "2":
        field = "duration"
    elif choice == "3":
        field = "play_count"
    else:
        print("Please choose 1, 2 or 3.")
        return
    for item in quick_sort(library.items, field):
        print(item.display())


def do_stats(library):
    most = library.most_played()
    if most is None:
        print("The library is empty.")
        return
    print("Most played:", most.display())
    print("Longest:", library.longest().display())
    print("Total listening time:", library.total_seconds() // 60, "minutes")
    print("Songs per genre:", library.genre_counts())


def do_add(library):
    title = ask_text("Title: ")
    artist = ask_text("Artist: ")
    album = ask_text("Album: ")
    genre = ask_text("Genre: ")
    year = ask_number("Year: ")
    seconds = ask_length()
    new_id = "T-" + str(len(library.items) + 1).zfill(3)     # T-016, T-017, ...
    new_song = Song(new_id, title, seconds, artist, album, genre, year, 0, [])
    try:
        library.add_track(new_song)
        print("Added:", new_song.display())
    except DuplicateTrackError as error:
        print(error)


def playlist_menu(library, playlist):
    while True:
        print()
        print("--- Playlist:", playlist.name, "---")
        print("1. Add a track by ID")
        print("2. Remove a track by ID")
        print("3. Show playlist")
        print("4. Back")
        choice = input("Choose 1-4: ").strip()
        if choice == "1":
            track_id = ask_text("Track ID (like T-001): ")
            item = find_item(library, track_id)
            if item is None:
                print("No track with that ID.")
            else:
                try:
                    playlist.add(item)
                    print("Added:", item.title)
                except DuplicateTrackError as error:
                    print(error)
        elif choice == "2":
            track_id = ask_text("Track ID to remove: ")
            if playlist.remove(track_id.upper()):
                print("Removed.")
            else:
                print("That ID is not in the playlist.")
        elif choice == "3":
            playlist.show()
            print("Total:", playlist.total_text())
        elif choice == "4":
            return
        else:
            print("Please choose 1, 2, 3 or 4.")

def do_ask(library):
    question = input("Ask about your library: ").strip()
    print("Thinking... (the first answer can take up to a minute)")
    answer, used = ask(question, library.items)
    print()
    print(answer)

def main():
    library = MusicLibrary()
    library.load()
    playlist = Playlist("My Playlist")
    while True:
        show_menu()
        choice = input("Choose 1-8: ").strip()
        if choice == "1":
            library.show_all()
        elif choice == "2":
            do_search(library)
        elif choice == "3":
            do_sort(library)
        elif choice == "4":
            do_stats(library)
        elif choice == "5":
            do_add(library)
        elif choice == "6":
            playlist_menu(library, playlist)
        elif choice == "7":
            do_ask(library)
        elif choice == "8":
            library.save()
            print("Saved. Goodbye!")
            break
        else:
            print("Please choose a number from 1 to 8.")


if __name__ == "__main__":
    main()


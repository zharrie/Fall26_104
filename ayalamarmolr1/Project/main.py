from pathlib import Path
from media import Song
from library import MusicLibrary, DuplicateItemError, InvalidItemError, parse_duration
from playlist import Playlist
from algorithms import merge_sort
import ai_assistant
# imports classes and functions from my other files
DATA_FILE = Path(__file__).parent / "data" / "music_library.json"
# location of my json file that stores my songs

def show_items(items):
    if len(items) == 0:
        print("No matching items found")
    else:
        for item in items:
            print(item.display())
# checks if list is empty and displays the items in the list if not

def add_song(library):
    print("\nAdd a song")

    item_id = input("Enter song ID: ").strip()
    title = input("Enter title: ").strip()
    artist = input("Enter artist: ").strip()
    album = input("Enter album: ").strip()
    genre = input("Enter genre: ").strip()
    mood = input("Enter mood: ").strip()
# gets info from user for the new song
    try:
        duration = parse_duration(input("Enter duration (seconds or mm:ss): "))
        year = int(input("Enter year: "))
        play_count = int(input("Enter play count: "))
# gets users input and converts it to numbers and then checks duration
        if title == "" or artist == "" or genre == "":
            raise InvalidItemError("Missing song information")
#manually raising an exception if any of the feilds are empty

        song = Song(item_id, title, duration, play_count,
                    artist, album, genre, year, mood)
# creates a Song object from media.py
        library.add_item(song)
        print("Song saved")
# will add song to library and saving it
    except ValueError:
        print("Invalid number")

    except (DuplicateItemError, InvalidItemError) as problem:
        print(problem)
#makes sure to handle invalid input so it will not crash
def search_songs(library):
    artist = input("Enter artist or leave blank: ")
    album = input("Enter album or leave blank: ")
    genre = input("Enter genre or leave blank: ")
    year = input("Enter year or leave blank: ")

    matches = library.search_songs(genre, year, artist, album)
    show_items(matches)


def sort_songs(library):
    songs = library.get_songs()
# gets list of songs from the library
    print("1. Title")
    print("2. Artist")
    print("3. Duration")
    print("4. Album")
    print("5. Play count")

    choice = input("Sort by: ")
# letting the user choose what feild to sort by
    if choice == "1":
        field = "title"
    elif choice == "2":
        field = "artist"
    elif choice == "3":
        field = "duration"
    elif choice == "4":
        field = "album"
    elif choice == "5":
        field = "play_count"
    else:
        print("Invalid choice")
        return

# uses merge sort from algorithms.py
    merge_sort(songs, 0, len(songs) - 1, field)
    show_items(songs)
# starts at index 0 and ends at the last index on the list

def create_playlist(library):
    songs = library.get_songs()

    if len(songs) == 0:
        print("No songs available")
        return

    name = input("Enter playlist name: ")

    if name.strip() == "":
        print("Playlist needs a name")
        return

    playlist = Playlist(name)
# creates a new playlist object with the users inputted name
    show_items(songs)

    while True:
        song_id = input("Enter song ID or type done: ")

        if song_id.lower() == "done":
            break
# will keep asking user to enter song ID until they type done
        found_song = None
# it wasn't found
        for song in songs:
            if song.item_id.lower() == song_id.lower():
                found_song = song
                break
# then prints not found 
        if found_song is None:
            print("Song not found")
        else:
            playlist.add_song(found_song)
# adds the song to the playlist if it was found
    playlist.display()
    playlist.save()


def ask_ai(library):
    question = input("Ask the music assistant: ")

    if question.strip() == "":
        print("Enter a question")
        return

# Sends the question to ai_assistant.py
    answer, sources = ai_assistant.ask(question, library.get_songs())
    print(answer)

# creates a musiclibrary object and loads the json data
def main():
    library = MusicLibrary(DATA_FILE)
    library.load()
# the while keeps running until the user exits
    while True:
        print("\n====== MUSIC LIBRARY ======")
        print("1. View songs")
        print("2. Add song")
        print("3. Search songs")
        print("4. Sort songs")
        print("5. Create playlist")
        print("6. View statistics")
        print("7. Ask AI assistant")
        print("8. Save library")
        print("9. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            show_items(library.get_songs())

        elif choice == "2":
            add_song(library)

        elif choice == "3":
            search_songs(library)

        elif choice == "4":
            sort_songs(library)

        elif choice == "5":
            create_playlist(library)

        elif choice == "6":
            library.show_statistics()

        elif choice == "7":
            ask_ai(library)

        elif choice == "8":
            library.save()
            print("Library saved")

        elif choice == "9":
            library.save()
            print("Goodbye")
            break
# 9 is the exit
        else:
            print("Invalid choice")

# will only run the main function if this file is being run directly and not imported
if __name__ == "__main__":
    main()
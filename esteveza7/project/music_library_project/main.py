if __package__:
    from . import ai_assistant
    from .library import MusicLibrary
    from .media import LibraryError, Podcast, Song
    from .playlist import Playlist
    from .stats import compute_statistics, sort_library
else:
    import ai_assistant
    from library import MusicLibrary
    from media import LibraryError, Podcast, Song
    from playlist import Playlist
    from stats import compute_statistics, sort_library


def prompt_non_empty(label):
    while True:
        val = input(label).strip()
        if val:
            return val
        print("Input cannot be empty. Please try again.")


def prompt_int(label, min_val=None):
    while True:
        raw = input(label).strip()
        try:
            num = int(raw)
            if min_val is not None and num < min_val:
                print(f"Please enter an integer >= {min_val}.")
                continue
            return num
        except ValueError:
            print("Invalid number. Please enter digits only.")


def main():
    library = MusicLibrary()
    library.load()
    active_playlist = Playlist("My Favorites")

    while True:
        print("\n" + "=" * 50)
        print("MUSIC LIBRARY ORGANISER & AI PLAYLIST CURATOR")
        print("=" * 50)
        print("1. View all tracks (sorted)")
        print("2. Search library (artist / album / genre / year / title)")
        print("3. Add a new Song or Podcast")
        print("4. Manage active playlist (add / remove / view)")
        print("5. View library statistics")
        print("6. Ask AI Playlist Curator (Local RAG)")
        print("0. Save & Exit")

        choice = input("\nSelect an option (0-6): ").strip()

        if choice == "1":
            if not library.items:
                print("Library is currently empty.")
                continue
            crit = input("Sort by (title / artist / album / duration / play_count) [title]: ").strip().lower()
            if crit not in {"title", "artist", "album", "duration", "play_count"}:
                crit = "title"
            order = input("Descending? (y/n) [n]: ").strip().lower() == "y"
            for item in sort_library(library.items, criterion=crit, reverse=order):
                print(" ", item.summary())

        elif choice == "2":
            field = input("Search field (title / artist / album / genre / year): ").strip().lower()
            if field not in {"title", "artist", "album", "genre", "year"}:
                print("Invalid search field.")
                continue
            query = prompt_non_empty(f"Enter {field} to search: ")
            matches = library.search(field, query)
            if not matches:
                print("No matching tracks found.")
            else:
                for item in matches:
                    print(" ", item.summary())

        elif choice == "3":
            kind = input("Type (1 = Song, 2 = Podcast): ").strip()
            try:
                tid = prompt_non_empty("Track ID (e.g., TRK-016): ")
                title = prompt_non_empty("Title: ")
                duration = prompt_non_empty("Duration (mm:ss or seconds): ")
                tags_raw = input("Mood/activity tags (comma-separated): ").strip()
                tags = [t.strip() for t in tags_raw.split(",") if t.strip()]

                if kind == "1":
                    artist = prompt_non_empty("Artist: ")
                    album = prompt_non_empty("Album: ")
                    genre = prompt_non_empty("Genre: ")
                    year = prompt_int("Release Year: ", min_val=1900)
                    item = Song(tid, title, duration, artist, album, genre, year, tags=tags)
                elif kind == "2":
                    show = prompt_non_empty("Podcast Show: ")
                    episode = prompt_int("Episode Number: ", min_val=1)
                    narrator = prompt_non_empty("Narrator/Host: ")
                    item = Podcast(tid, title, duration, show, episode, narrator, tags=tags)
                else:
                    print("Invalid media type selected.")
                    continue

                library.add_item(item)
                print(f"Added and saved: {item.summary()}")
            except LibraryError as exc:
                print(f"[error] {exc}")

        elif choice == "4":
            print(active_playlist.display())
            sub = input("\nPlaylist action: (a)dd by ID, (r)emove by ID, (n)ew playlist, (b)ack: ").strip().lower()
            if sub == "a":
                tid = prompt_non_empty("Enter Track ID to add: ")
                item = library.get_by_id(tid)
                if not item:
                    print(f"Track ID '{tid}' not found in library.")
                else:
                    try:
                        active_playlist.add_item(item)
                        print(f"Added '{item.title}' to {active_playlist.name}.")
                    except LibraryError as exc:
                        print(f"[error] {exc}")
            elif sub == "r":
                tid = prompt_non_empty("Enter Track ID to remove: ")
                removed = active_playlist.remove_item(tid)
                print(f"Removed '{removed.title}'." if removed else "Track not in playlist.")
            elif sub == "n":
                new_name = prompt_non_empty("New playlist name: ")
                active_playlist = Playlist(new_name)
                print(f"Created playlist '{active_playlist.name}'.")

        elif choice == "5":
            print(compute_statistics(library.items))

        elif choice == "6":
            question = input("\nAsk the AI Curator (e.g., 'Build a 15-minute focus playlist'): ")
            answer, hits = ai_assistant.ask(question, library.as_dicts())
            print("\n" + answer)
            if hits:
                save_pl = input("\nLoad these retrieved tracks into active playlist? (y/n): ").strip().lower()
                if save_pl == "y":
                    active_playlist = Playlist("AI Curated Set")
                    for rec in hits:
                        item = library.get_by_id(rec["track_id"])
                        if item:
                            active_playlist.add_item(item)
                    print(active_playlist.display())

        elif choice == "0":
            library.save()
            print("Library saved. Goodbye!")
            break
        else:
            print("Invalid menu choice. Please enter a number from 0 to 6.")


if __name__ == "__main__":
    main()

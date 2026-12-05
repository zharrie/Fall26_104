# Music Library Organizer — Complete Beginner's Guide

This document explains the purpose of this project, how to start it, what each
file contains, how the code pieces work together, and what the program does
when you use each menu option. It is written for readers who are new to Python
and programming.

## 1. Project objective

The objective is to build a small command-line music library organizer and
playlist curator. It stores information about songs and podcast episodes,
then lets a person:

- list and sort the stored items;
- search for items by selected information;
- add new song or podcast records;
- make and edit one temporary playlist;
- see summary statistics; and
- ask an optional local AI model to find relevant tracks and describe them.

The word **track** in this project means a record describing a song or podcast.
The program does not contain, stream, or play audio. For example, a song record
stores its title and artist, not an MP3 file.

The basic data path is:

```text
data/library.json
        |
        | read when the program starts
        v
Song / Podcast objects in a MusicLibrary
        |
        +--> search, sort, statistics, playlist
        |
        +--> local retrieval --> optional Ollama model
        |
        | write when an item is added or the user exits
        v
data/library.json
```

The music library works without AI. Ollama is an optional additional service
used only for natural-language answers in menu option 6.

## 2. A few programming words used in this guide

These terms are useful for understanding the rest of the README:

- A **file** is a named collection of text or data stored on disk. A `.py`
  file contains Python source code; a `.json` file contains structured data.
- A **program** is instructions a computer executes. Python reads the `.py`
  files and performs their instructions.
- A **function** is a named group of instructions that can be called to do a
  job. For example, `format_duration(225)` returns a readable duration.
- A **class** is a recipe for creating objects. `Song` is a class; one
  particular song loaded from the JSON file is an object made from that class.
- An **object** keeps related data and behavior together. A song object has a
  title, duration, artist, and methods for printing a summary or making a
  dictionary.
- An **attribute** is a value stored on an object. For example,
  `song.track_id` is the track ID attribute.
- A **method** is a function that belongs to a class or object. For example,
  `library.load()` is a method of `MusicLibrary`.
- An **import** makes code from one Python file available in another file.
- A **list** is an ordered collection written with square brackets, such as
  `["focus", "chill"]`.
- A **dictionary** stores named values, much like labeled fields on a form.
  In Python it looks like `{"title": "Midnight Transit"}`.
- **JSON** (JavaScript Object Notation) is a text format for storing lists and
  dictionaries so data can be saved and loaded.
- An **exception** is Python's way of reporting that an operation could not
  be completed. This project defines exceptions for invalid media and
  duplicate IDs so the program can show helpful messages.
- A **module** is one Python source file. For example, `media.py` is a module.
- A **package** is a directory Python can import as a group of modules. This
  project directory is a package because it contains `__init__.py`.
- **Local** means on this computer. The Ollama model used here runs on the
  computer rather than being called as a hosted AI API.

## 3. Project folder and what each file is for

The project has the following files:

```text
music_library_project/
├── README.md
├── TESTS.md
├── __init__.py
├── main.py
├── media.py
├── library.py
├── playlist.py
├── stats.py
├── ai_assistant.py
├── rag.py
├── llm_client.py
└── data/
    └── library.json
```

`TESTS.md` currently contains no test instructions or test code. It is not
loaded or used by the application.

### `README.md`

This file. It is documentation for people, not Python code. A Markdown heading
starts with `#`; backticks are used to make file names, commands, and code
names easier to recognize.

### `__init__.py`

This tiny Python file contains a package description. Its presence marks
`music_library_project` as an importable Python package. It lets Python find
the contained modules when the program is started using `python -m`.

### `main.py`

This is the user interface and program entry point. It prints the numbered
menu, asks questions with `input()`, checks answers, calls the other modules,
and prints results. It coordinates the application but does not implement the
JSON parser, media classes, sorting algorithm, or AI retrieval itself.

### `media.py`

Defines the data objects representing artists, albums, songs, podcasts, and
their shared parent type. It also checks media values and converts duration
between stored seconds and readable `minutes:seconds` text. Both `library.py`
and `playlist.py` use these classes and validation rules.

### `library.py`

Defines `MusicLibrary`, which owns the collection of song and podcast objects.
It reads and writes `data/library.json`, prevents duplicate track IDs, looks
up records, searches the collection, and converts objects to dictionaries for
the AI retrieval feature.

### `playlist.py`

Defines an in-memory playlist. It can add and remove items, calculate the
playlist's total duration, and format the playlist for display. It does not
save playlist membership to the JSON file.

### `stats.py`

Contains the merge sort algorithm used to sort tracks, plus the code that
calculates statistics such as total listening time, most-played item, and
genre counts.

### `ai_assistant.py`

Connects local track retrieval to the language model. It validates the
question, asks `rag.py` for relevant records, builds a prompt, calls
`llm_client.py`, and chooses an offline answer if the model cannot be used.

### `rag.py`

RAG means **retrieval-augmented generation**. In this application, retrieval
means finding likely relevant records from the local JSON-backed library.
Augmented generation means giving those records to the language model as
evidence for its answer. This module contains the keyword matching,
pre-filtering, duration facts, prompt context, and deterministic offline
answer. It does not use a vector database or embeddings.

### `llm_client.py`

Sends an HTTP request to the Ollama service on this computer and returns the
model's response. It uses Python's built-in `urllib` module, so no additional
Python HTTP package is needed.

### `data/library.json`

Contains the starting collection of 15 fictional sample records: 13 songs and
2 podcasts. The app reads this file when it starts and writes updated library
records back to it when saving.

## 4. Requirements and starting the program

### Required

- Python 3 must be installed.
- The main library functions use only Python's standard library: modules
  included with Python itself. There is no `pip install` step for those
  features.

### Optional

- Ollama must be installed and running only if you want answers generated by
  the local language model.
- The default model name in `llm_client.py` is `qwen3:1.7b`. The model must be
  downloaded in Ollama before it can answer.

### Start from the repository root

The repository root is the top-level folder containing `esteveza7`. Run:

```bash
python esteveza7/project/music_library_project/main.py
```

### Start from `esteveza7/project`

First change the terminal's current folder to `esteveza7/project`, then run:

```bash
python -m music_library_project.main
```

The `-m` option tells Python to run a module by its package name. Both commands
start the same menu.

In `main.py`, the `if __package__` check selects imports appropriate for the
chosen launch method. When Python runs a module inside the package,
`__package__` is set and imports such as `from .library import MusicLibrary`
are used. When Python runs `main.py` directly as a script, sibling files are
imported with names such as `from library import MusicLibrary`. This allows
both launch commands to work.

## 5. What happens when the program starts and exits

1. Python begins at the bottom of `main.py`.
2. The `if __name__ == "__main__":` condition is true when the file is being
   run as the program, so it calls `main()`.
3. `main()` creates a `MusicLibrary` object.
4. `library.load()` reads `data/library.json` and turns each JSON dictionary
   into either a `Song` or `Podcast` object.
5. `main()` creates an empty playlist named `My Favorites`.
6. The menu repeats until option **0** is selected.
7. When the user exits, `library.save()` converts all library objects back
   into dictionaries and writes them as JSON.

Adding a song or podcast also saves the library immediately. This means those
additions are persisted even before the user chooses the exit option. Playlist
changes are different: they are held in memory only, and are lost when the
program ends.

## 6. The menu explained

The menu is printed by the loop in `main()`. Each menu choice is read as text,
then compared with `"1"`, `"2"`, and so on. The quotes matter because
`input()` returns text even if a person types a number.

### Option 1 — View and sort all tracks

1. If there are no library items, the app says the library is empty.
2. Otherwise, it asks for one of five sort fields: `title`, `artist`, `album`,
   `duration`, or `play_count`.
3. The answer is trimmed and converted to lower-case.
4. Any other sort value is replaced with `title`.
5. The app asks if the sort should be descending. Only the answer `y` selects
   descending order.
6. `sort_library()` returns an ordered copy, and each object's `summary()`
   method is printed.

For songs, artist and album sorts use the song's artist and album. For podcasts,
those same sort fields use the narrator and show name. Duration is stored in
seconds; play count is numeric.

### Option 2 — Search the library

The supported fields are title, artist, album, genre, and year. The app checks
the selected field before searching. A query is required and cannot be blank.
`MusicLibrary.search()` performs case-insensitive substring matching:
searching for `mid` can find `Midnight Transit`.

Title search checks songs and podcasts. Artist, album, genre, and year search
only apply to songs because podcasts do not have those song fields.

### Option 3 — Add a song or podcast

The app first asks for type `1` (song) or `2` (podcast), then asks for common
fields:

- **Track ID:** Required identifier such as `TRK-016`. It must be unique in
  the library.
- **Title:** Required name of the song or podcast episode.
- **Duration:** Required as `minutes:seconds` (for example `3:45`) or a
  positive number of seconds.
- **Tags:** Optional words separated by commas. Extra spaces around each tag
  are removed; empty tags are ignored.

A song additionally requires artist, album, genre, and a release year of at
least 1900. A podcast additionally requires show name, episode number of at
least 1, and narrator/host.

The input helper functions reject missing text and invalid integers. Media
constructors perform further validation. On success, the library checks for a
duplicate ID, appends the new object, saves the JSON file, and prints a
summary. Domain errors derive from `LibraryError` and are caught here to
display a readable error.

### Option 4 — Manage the active playlist

The screen first displays the current playlist, then accepts:

- **a — add:** Ask for a track ID, find it in the library, then add that object
  to the playlist. A missing ID and a duplicate playlist item are reported.
- **r — remove:** Ask for an ID and remove that item if present.
- **n — new playlist:** Ask for a name and replace the active playlist with a
  new, empty playlist using that name.
- **b — back:** Make no playlist change and continue to the main menu.

Only one active playlist is kept at a time. Creating a new playlist replaces
the previous active playlist rather than keeping multiple named playlists.
Playlists are not serialized into the JSON library.

### Option 5 — View statistics

`compute_statistics()` reports:

- the number of items;
- total listening time, in a human-readable form and raw seconds;
- the item with the highest play count;
- the item with the longest duration; and
- a category count for each song genre and for podcasts.

If two items tie for most played or longest, the first one encountered is
reported. Podcast records are grouped under the category `Podcast`.

### Option 6 — Ask the AI Playlist Curator

The app asks for a natural-language question, such as “Suggest focus tracks.”
It converts the library objects into dictionaries and passes them to
`ai_assistant.ask()`. The assistant uses local keyword retrieval to choose
records before sending a prompt to Ollama. The user can optionally replace the
active playlist with the retrieved records.

The response is not a guarantee of perfect recommendations. Retrieval is
based on overlapping words and metadata, not human understanding. The AI
answer is labeled for review. If Ollama is not usable, the program prints a
warning and shows a locally generated summary instead.

### Option 0 — Save and exit

Calls `library.save()`, prints a goodbye message, and breaks out of the menu
loop. A **break** is a Python instruction that exits the current loop.

### Invalid main-menu choice

If the input is not `0` through `6`, the app prints an error and starts the
menu loop again.

## 7. Python concepts visible in the source

Understanding these patterns helps make sense of the file-by-file reference:

- `import json` loads Python's built-in JSON tools so dictionaries and lists
  can be read from or written to a `.json` file.
- `from pathlib import Path` imports a helper for constructing file-system
  paths. `Path(__file__).parent` means “the folder containing this Python
  source file.”
- `if` and `elif` choose which block to run based on a condition. `else`
  handles the other branch. `while True` repeats until a `break` or other
  exit occurs.
- `for item in items` processes each item in a collection.
- `try` starts code that may fail; `except` handles named errors; `raise`
  creates an error to report invalid input.
- `return` gives a result back to the code that called a function. `print()`
  displays text; it does not return the displayed text for further use.
- A default parameter such as `k=5` is used when the caller does not supply
  that argument.
- `None` represents “no value” or “not found.”
- `isinstance(value, Song)` asks whether an object was created from the
  `Song` class (or a subclass of it).
- `class Song(MediaItem)` means `Song` inherits common behavior from
  `MediaItem`. The child class adds song-specific information.
- `super().__init__(...)` calls the parent class constructor so the common
  attributes are initialized before the child class sets its own fields.
- `f"Track {track_id}"` is an f-string: expressions inside braces are
  replaced with their values to build text.
- `.strip()` removes whitespace at the beginning and end of text;
  `.lower()` makes text lower-case for comparisons.
- `and` requires both conditions to be true; `or` requires at least one.
- A comprehension such as `[item.to_dict() for item in self.items]` builds a
  new list by running the expression for each item.
- `if __name__ == "__main__":` distinguishes starting a file as a program
  from importing it for use by another file.

## 8. File-by-file source code walkthrough

This section follows the project files and explains their constants, classes,
functions, and important code blocks.

### 8.1 `__init__.py`

The file contains a module docstring:

```python
"""Music library organizer and playlist curator."""
```

A **docstring** is a string placed at the start of a module, class, or
function to describe it. This one briefly names the package. The file does
not create application objects or run the menu.

### 8.2 `media.py`

This module describes the data and rules for a single library item.

#### Error classes

All three classes inherit from Python's `Exception` class either directly or
indirectly. This lets callers catch project-specific problems without
catching every possible Python error.

- `LibraryError(Exception)` is the common parent for errors the app knows how
  to report.
- `DuplicateTrackError(LibraryError)` means a track ID is already in use.
- `MalformedRecordError(LibraryError)` means required media information is
  missing or invalid.

#### `parse_duration(value)`

Converts user or file input to an integer number of seconds:

1. If `value` is a boolean (`True` or `False`), it raises
   `MalformedRecordError`. A boolean is technically an integer-like value in
   Python, but it does not make sense as a duration.
2. It converts the value to text and trims whitespace.
3. If the text contains `:`, it splits it into exactly two parts. Both parts
   must be integers. The first is minutes; the second is seconds.
4. Negative minutes, negative seconds, or seconds of 60 or more are rejected.
5. It calculates `minutes * 60 + seconds`.
6. Without `:`, it parses the text as a number of seconds. `int(float(text))`
   means decimal input is converted to a number and any fractional part is
   truncated.
7. A total of zero or less is rejected.
8. A valid total is returned as an integer.

The function raises `MalformedRecordError` for recognized invalid duration
inputs. For example, `"3:45"` becomes `225`, while `"3:60"` is invalid.

#### `format_duration(seconds)`

Turns a number of seconds into `minutes:ss`. Integer division (`//`) finds the
whole minutes. Remainder (`%`) finds the leftover seconds. The `:02d` part of
the formatted string pads the seconds to two digits. For example, `225`
becomes `"3:45"` and `65` becomes `"1:05"`.

#### `Artist`

`Artist(name)` converts the provided name to text, trims surrounding
whitespace, rejects an empty result, and saves the cleaned string as `.name`.
Songs store an `Artist` object rather than only a raw string.

#### `Album`

`Album(title, year)` trims and checks the album title, then converts `year`
to an integer. It stores the results as `.title` and `.year`. If the year
cannot be converted, it raises `MalformedRecordError`. The class only checks
that a year is numeric; the interactive song form imposes the additional
minimum year of 1900.

#### `MediaItem`

This is the base class shared by songs and podcasts. The constructor accepts
`track_id`, `title`, `duration`, optional `play_count` (default `0`), and
optional `tags` (default `None`).

It:

1. converts the ID and title to text and trims them;
2. rejects a blank ID or title;
3. passes duration through `parse_duration()`;
4. converts play count to an integer; and
5. copies tags into a list, or uses an empty list if no tags were provided.

Its attributes are `.track_id`, `.title`, `.duration`, `.play_count`, and
`.tags`.

- `summary()` returns text with ID, title, formatted duration, and play count.
- `to_dict()` returns a dictionary with common fields. It initially labels
  the type `"media"`; each child class changes that value to its actual type.

#### `Song`

`Song` inherits the common ID, title, duration, play count, tags, and methods
from `MediaItem`. It also accepts artist, album, genre, and year.

The constructor first calls `super().__init__()` to validate and set the
shared fields. It then:

- keeps `artist` if it is already an `Artist`, otherwise makes an `Artist`;
- keeps `album` if it is already an `Album`, otherwise makes an `Album`
  using the provided year;
- trims the genre string and rejects it if blank; and
- sets `.year` from the album's `.year`.

`summary()` overrides the base summary and includes the artist, album, year,
genre, duration, and plays. `to_dict()` starts with the base dictionary,
changes `"type"` to `"song"`, and adds artist, album, genre, and year as plain
JSON-compatible values.

#### `Podcast`

`Podcast` also inherits from `MediaItem`. It adds `.show`, `.episode`, and
`.narrator`. The constructor converts show and narrator to trimmed strings,
converts episode to an integer, and rejects a blank show or narrator.

`summary()` displays show name, episode number, title, host, duration, and
plays. `to_dict()` starts with the shared dictionary, sets `"type"` to
`"podcast"`, and adds show, episode, and narrator.

### 8.3 `library.py`

#### Imports and data path

- `json` reads and writes JSON text.
- `Path` builds a path without relying on the terminal's current directory.
- The conditional media imports work for both package and direct-script
  execution.
- `DATA_FILE` is built from `Path(__file__).parent`, meaning the directory
  that contains `library.py`, followed by `data/library.json`. This is why
  running the program from a different folder does not change which library
  file is used.

#### `MusicLibrary`

The constructor accepts an optional file path. If none is provided, it uses
`DATA_FILE`. It stores the path in `.filepath` and starts `.items` as an empty
list.

#### `load()`

This method reads and validates the stored collection:

1. It empties `.items`, so calling `load()` again replaces the existing
   in-memory collection.
2. It opens the JSON file as UTF-8 text and passes its contents to
   `json.load()`.
3. If the file does not exist, it prints a notice and keeps an empty library.
4. If reading is denied, it prints a permission error.
5. If the file is not valid JSON, it prints the line number and JSON error.
6. For each decoded record, it calls `_make_item()` to build a `Song` or
   `Podcast`.
7. It adds each valid object with `auto_save=False`, so loading does not
   rewrite the file.
8. A malformed record, duplicate ID, missing expected key, or invalid value
   is reported as a warning and skipped; loading continues with other records.

The JSON file is expected to contain a list of record dictionaries.

#### `save()`

This method:

1. creates the parent directory if it does not already exist;
2. calls `to_dict()` on every object in `.items`;
3. opens `.filepath` for writing using UTF-8; and
4. writes a JSON array with indentation of two spaces.

The file is rewritten with the current collection. A permission error is
printed. Other filesystem errors are not caught by this method.

#### `_make_item(rec)`

The leading underscore is a Python naming convention that signals “internal
helper; normally called by this module.” It looks at `rec["type"]`, converting
it to lower-case text. If the type is `"podcast"`, it reads show, episode,
and narrator fields and creates a `Podcast`. Any other or missing type is
treated as a song, and the song fields are read.

Both types accept `play_count` with a default of zero and `tags` with a
default of an empty list. Required fields are accessed by name, so missing
fields raise `KeyError` and are handled by `load()`.

#### `add_item(item, auto_save=True)`

It calls `get_by_id()` to check whether the new object's ID is already in
`.items`. If so, it raises `DuplicateTrackError`. Otherwise, it appends the
object. If `auto_save` is true, it immediately writes the library to disk.
Loading uses false to avoid writing after every loaded record.

#### `get_by_id(track_id)`

It trims and lower-cases the requested ID, then compares it against each
stored item's lower-cased ID. It returns the first matching object. If there
is no match, it returns `None`.

#### `search(field, query)`

It trims and lower-cases the query, checks every item, and returns a new list
of matches. The test `q in value.lower()` is a case-insensitive substring
test. `title` checks all media. `artist`, `album`, `genre`, and `year` check
only objects that are `Song` instances.

The menu limits the field to known values. If another caller passes an
unsupported field, this method simply finds no matches.

#### `as_dicts()`

It calls `to_dict()` for every item and returns a list of dictionaries. This
creates the plain-data form used by the retrieval functions; the objects in
the library remain objects.

### 8.4 `playlist.py`

This module imports `DuplicateTrackError` and `format_duration` from
`media.py`, using the appropriate import form for package or script execution.

#### `Playlist(name)`

Trims the supplied name. If the name is missing or only whitespace, it uses
`"Untitled Playlist"`. It initializes `.items` as an empty list.

#### `add_item(item)`

Loops through current playlist items and compares track IDs. If a matching ID
exists, it raises `DuplicateTrackError`; otherwise it appends the object.
The method stores the same media object used by the library, rather than a
separate copy.

#### `remove_item(track_id)`

Trims and lower-cases the requested ID. It loops through items with their
positions. If it finds a match, `pop(index)` removes and returns that object.
If the loop finishes without a match, it returns `None`.

#### `total_duration_seconds()`

Starts a total at zero and adds each item's `.duration`. The result is the
playlist length in seconds.

#### `display()`

Builds a list of lines, beginning with the playlist's name, item count, and
formatted total length. It then either adds a message saying the playlist is
empty or adds a numbered summary for every item. `"\n".join(lines)` combines
the lines into one string, which `main.py` prints.

### 8.5 `stats.py`

This module imports `Song` to distinguish songs from podcasts and
`format_duration` to display totals.

#### `merge_sort(items, key_fn, reverse=False)`

This is a hand-written recursive merge sort. A **recursive** function calls
itself on smaller input:

1. If the list has zero or one item, it returns a copy; such a list is already
   sorted.
2. It finds the middle position with `len(items) // 2`.
3. It splits the list into a left half and right half.
4. It recursively sorts each half with the same key function and direction.
5. It calls `_merge()` to combine the sorted halves.

`key_fn` is a function that says which value to compare for each item.
`reverse` chooses ascending or descending order. The algorithm takes
`O(n log n)` time and `O(n)` extra space for a list of `n` items.

#### `_merge(left, right, key_fn, reverse)`

This helper assumes `left` and `right` are already sorted. It keeps two
positions, `i` and `j`, pointing at the next unused item in each half.
While both halves still have items, it:

1. calculates each current item's key;
2. chooses the lower key for ascending order or the higher key for descending
   order;
3. appends the chosen item to `merged`; and
4. moves that half's position forward by one.

After one half runs out, `extend()` appends all leftover items from the other
half. Equal keys are taken from the left half first.

#### `sort_library(items, criterion="title", reverse=False)`

Selects a `key_fn` based on `criterion`:

- `artist`: song artist name or podcast narrator;
- `album`: song album title or podcast show name;
- `duration`: numeric seconds;
- `play_count`: numeric play count; and
- anything else: lower-case title.

It passes the selected key function and direction to `merge_sort()` and
returns the sorted list. The original list is not sorted in place.

#### `compute_statistics(items)`

If `items` is empty, returns `"Library is empty."`. Otherwise it:

1. uses the first item as the initial most-played and longest item;
2. loops over all items to update those two choices when a larger value is
   found;
3. adds every duration to the total seconds;
4. counts songs by genre and all podcasts under `"Podcast"`;
5. formats the totals, selected item names, and category counts as one
   multi-line string; and
6. returns that string to `main.py` to print.

Because the values are updated only when a strictly larger value is found,
ties keep the first item encountered.

### 8.6 `ai_assistant.py`

Imports `llm_client` and `rag` from the same package (or as sibling modules
when directly run).

#### `ask(question, records, id_field="track_id", k=5)`

This is the entry point for the AI feature:

1. If the question is missing or whitespace-only, it returns a prompt asking
   for a question and an empty hit list.
2. It calls `rag.retrieve()` to select relevant records.
3. If there are no relevant records, it returns a “no matching tracks”
   message and an empty hit list. It does not call Ollama.
4. It fills `rag.PROMPT_TEMPLATE` with the cleaned question, calculated
   facts, and serialized records.
5. It calls `llm_client.generate(prompt)`.
6. If `generate()` raises `LLMUnavailable`, it prints a warning and returns
   `rag.offline_answer()` with the retrieved records.
7. If the model response contains `NOT_IN_SOURCES`, it replaces the response
   with a user-friendly insufficient-data message.
8. Otherwise it adds an AI review warning and the IDs of all retrieved hits.

The function always returns a pair: `(answer_text, hits)`. `hits` is a list of
record dictionaries. `main.py` uses those records to offer to load them into
the active playlist.

### 8.7 `rag.py`

Imports `json` for converting records into text, `re` for pattern matching,
and `format_duration` for exact duration displays.

#### Constants

- `MAX_CONTEXT_CHARS = 4000` limits the serialized source context inserted
  into the AI prompt.
- `STOPWORDS` is a set of common question words that do not help distinguish
  one track from another.
- `KNOWN_GENRES` lists genres that can be recognized and filtered before
  keyword ranking. Genre matching is exact after lower-casing.
- `PROMPT_TEMPLATE` contains the instructions and placeholders sent to the
  model. `{question}`, `{facts}`, and `{context}` are filled by
  `ai_assistant.ask()`.

#### `terms(value)`

Converts a value to lower-case text, finds groups of letters and digits using
a regular expression, removes words of two characters or fewer and words in
`STOPWORDS`, and returns the remaining distinct words as a set. A set contains
no duplicate words.

#### `search_text(record)`

If `record` is a dictionary, it serializes each value as JSON text and joins
the values into a searchable string. For other values, it serializes the
whole value. The function supports dictionaries because the AI path receives
the output of `MusicLibrary.as_dicts()`.

#### `prefilter(question, records)`

Starts with a copy of the input records. It then looks for two types of
explicit constraints:

- A decade such as `1990s` or `2020s`. If found, keep only records whose
  `year` value is an integer inside that decade.
- Any recognized genre in `KNOWN_GENRES`. If one or more appear, keep only
  records whose lower-case `genre` exactly matches one of them.

The function returns the filtered list. Podcast records do not have a
`year` or `genre`, so they are excluded when a decade or recognized genre
filter is active.

#### `retrieve(question, records, k=5)`

This function finds candidate records using a simple keyword scoring
algorithm:

1. Call `prefilter()` to apply explicit decade or genre restrictions.
2. Call `terms()` on the question to get distinct query words.
3. For each candidate, call `search_text()` and `terms()` to get its words.
4. Score the record as the number of words shared by the query and record.
5. Keep records with a score above zero and sort by score, highest first.
6. Look for a number followed by `min` or `minute` in the question. If one is
   found, use that number times 60 as a total-seconds limit.
7. Walk through the ranked records, skip duplicate IDs, and, once at least
   one item has been selected, skip a record if adding it would exceed the
   duration limit.
8. Stop after `k` records and return the selected dictionaries.

This is a lightweight heuristic. It does not guarantee an exact-duration
playlist or understand synonyms and meaning as a person would. Records with
no words in common with the question are not selected.

#### `compute_facts(hits)`

Adds up the integer duration values using Python and returns text containing
the hit count and exact total duration. The model receives this computed
value instead of being asked to do the arithmetic itself.

#### `build_context(records, id_field="track_id")`

For each record, creates a text block containing its source ID and JSON
contents. It adds whole blocks until the next block would exceed
`MAX_CONTEXT_CHARS`, then stops. It does not cut a record in half. The result
is the evidence section of the prompt.

#### `offline_answer(question, records, id_field="track_id")`

Creates a response without calling any AI model. The response includes an
offline-mode label, the question, count and total duration, and one line per
record with ID, title, artist (or podcast show), and duration.

### 8.8 `llm_client.py`

Imports `json` to encode request bodies and `urllib` tools to make HTTP
requests.

#### Configuration constants

- `HOST` is the Ollama base address: `http://localhost:11434`.
- `MODEL` is the default model: `qwen3:1.7b`.
- `TIMEOUT` is 180 seconds, the maximum time the default generation request
  waits.

#### `LLMUnavailable`

A project exception meaning that the model could not produce a usable answer.
`ai_assistant.ask()` catches this specific exception to select the offline
response.

#### `is_available(timeout=3)`

Requests `HOST + "/api/tags"`, the Ollama endpoint that lists installed
models. If the HTTP status is 200, it returns `True`. If a network or
operating-system error occurs, it returns `False`.

#### `_post(path, payload, timeout)`

An internal helper. It:

1. combines the base `HOST` and the supplied API `path`;
2. converts `payload` into JSON bytes;
3. sets the request content type to `application/json`;
4. sends the request with the supplied timeout;
5. reads the response bytes, decodes them as UTF-8, and parses the JSON; and
6. returns the resulting Python value.

#### `generate(prompt, model=MODEL, timeout=TIMEOUT)`

Creates a request for Ollama's `/api/generate` endpoint. The payload asks for
a non-streaming response, disables model “thinking” when supported, keeps the
model loaded for ten minutes, sets temperature to `0.2`, allows a context of
`4096`, and requests at most `400` generated tokens.

If Ollama returns HTTP 400, the client removes the optional `"think"` field
and retries once for compatibility with versions that do not support it.
Network errors and invalid JSON are wrapped as `LLMUnavailable`. If the
response has no non-empty `"response"` text, `LLMUnavailable` is raised.
Otherwise the trimmed answer text is returned.

The language model does not read `library.json` itself. `rag.py` selects and
serializes the records, and `ai_assistant.py` includes them in the request
prompt.

### 8.9 `data/library.json`

This file is a JSON array. A **JSON array** is a list of values surrounded by
square brackets. Each item in this array is a JSON object with named fields.
Curly braces mark an object, commas separate fields, and quoted text is a
string.

Song record example:

```json
{
  "track_id": "TRK-001",
  "type": "song",
  "title": "Midnight Transit",
  "artist": "Neon Harbor",
  "album": "Night Lines",
  "genre": "Electronic",
  "year": 2022,
  "duration": 245,
  "play_count": 42,
  "tags": ["focus", "chill", "study"]
}
```

Field meanings:

- `track_id`: unique ID used to find the record.
- `type`: tells the loader which object to construct: `"song"` or
  `"podcast"`.
- `title`: title of the song or podcast episode.
- `artist`: song artist; present on songs only.
- `album`: song album; present on songs only.
- `genre`: song genre; present on songs only.
- `year`: song release year as a JSON number; present on songs only.
- `show`: podcast show name; present on podcasts only.
- `episode`: podcast episode number as a JSON number; present on podcasts
  only.
- `narrator`: podcast host/narrator; present on podcasts only.
- `duration`: length in seconds, stored as a JSON number.
- `play_count`: number of plays, stored as a JSON number.
- `tags`: JSON array of descriptive strings used for retrieval.

A podcast uses `show`, `episode`, and `narrator` instead of song fields.
`play_count` and `tags` can be omitted from a record because the loader
defaults them to `0` and `[]`. Other required fields must be present. Keep
each `track_id` unique; duplicate IDs in a loaded file are skipped with a
warning.

The loader uses the stored duration to build an object. When the program
saves, `to_dict()` makes a JSON-compatible dictionary for every object and
`json.dump()` writes the full array. Editing or adding to this file manually
changes the collection the next time the app starts. The app's **3** menu
option is the safer way to add a record because it checks input and IDs.

## 9. Ollama: setup, request path, and fallback

Ollama is a separate application that serves a language model locally. It is
not a Python module and is not included in this project.

1. Install Ollama using the instructions for your operating system at
   [ollama.com](https://ollama.com/).
2. In one terminal, start the server:

   ```bash
   ollama serve
   ```

3. In another terminal, download this project's configured model:

   ```bash
   ollama pull qwen3:1.7b
   ```

4. Start the music library program and choose menu option **6**.

When a question is asked, the program first searches the local records. Only
the question plus the selected context and computed facts are sent to the
Ollama endpoint at `http://localhost:11434/api/generate`. This code does not
configure a cloud model or an API key.

If Ollama is stopped, the model has not been downloaded, or the request fails,
`llm_client.py` raises `LLMUnavailable`. `ai_assistant.py` catches it, prints a
warning, and calls `offline_answer()` so the feature can still describe
retrieved tracks without generated text. Other menu features do not require
Ollama.

## 10. Saving, persistence, and limitations

**Persistence** means information remains available after the program closes.
The library is persistent because its records are written to
`data/library.json`. The active playlist is not persistent because the code
does not save playlists anywhere.

The project has these limitations:

- It stores metadata, not playable audio.
- It manages one active playlist at a time.
- Playlist creation, additions, and removals are lost at exit.
- Search is a case-insensitive substring search, not a full-text database.
- AI retrieval is keyword overlap with optional decade/genre filters; it is
  not semantic search.
- The minute limit is a simple skip rule, not an algorithm that finds the
  best exact-length playlist.
- The Ollama model can produce incorrect wording, so AI answers show a review
  warning and should be checked against their listed sources.
- The project does not currently include an automated test suite. The empty
`TESTS.md` file does not run tests.

## 11. Manual walkthrough for a first-time user

1. Start the app using one of the commands in Section 4.
2. Enter `1` to view the sample collection. The list is sorted by title if you
   enter an unrecognized sort field.
3. Enter `2`, choose `title`, and search for `Midnight` to find
   `Midnight Transit`.
4. Enter `5` to see the total count and listening time.
5. Enter `4`, choose `a`, and enter `TRK-001` to add a sample track to the
   active playlist. Choose `r` and enter the same ID to remove it.
6. To add a test track, choose `3` and enter a new ID, such as `TRK-016`.
   Follow each prompt. The app saves the addition to the JSON file.
7. If Ollama is installed and running, choose `6` and ask for focus tracks.
   Otherwise, the project will show its offline response when local matching
   tracks are found.
8. Enter `0` to save and exit.

## 12. Quick reference: which file should I look at?

- To change prompts, menu wording, or user interaction: `main.py`.
- To change accepted media values or display formats: `media.py`.
- To change JSON loading, saving, search, or track-ID lookup: `library.py`.
- To change playlist behavior: `playlist.py`.
- To change sorting or statistics: `stats.py`.
- To change how an AI question is handled: `ai_assistant.py`.
- To change local matching, filters, prompt evidence, or offline summaries:
  `rag.py`.
- To change the Ollama address, model, timeout, or HTTP request:
  `llm_client.py`.
- To change the sample collection: `data/library.json`.
- To understand how all components fit together: this `README.md`.

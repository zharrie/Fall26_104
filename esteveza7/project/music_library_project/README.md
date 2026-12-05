# Music Library Organizer

A command-line music library and playlist curator for songs and podcasts. The
app can search, sort, and summarize the library, manage an active playlist, and
answer questions about local tracks with an optional Ollama-powered curator.

## Requirements

- Python 3
- Ollama is optional; without it, the curator provides an offline summary.

The library features use only the Python standard library.

## Run the application

From the repository root:

```bash
python esteveza7/project/music_library_project/main.py
```

Or, from `esteveza7/project`:

```bash
python -m music_library_project.main
```

The interactive menu lets you view and sort tracks, search by title, artist,
album, genre, or year, add songs and podcasts, manage a playlist, and view
library statistics. Choose **0** to save and exit.

## Library data

The app loads and saves its track records in `data/library.json`, relative to
the project directory. Newly added tracks are saved automatically.

## Optional Ollama curator

The AI curator uses the local Ollama service at `http://localhost:11434` and
the `qwen3:1.7b` model. Start the server in one terminal:

```bash
ollama serve
```

In another terminal, download the model and launch the app:

```bash
ollama pull qwen3:1.7b
```

Then run the app using one of the commands above and choose **6** to ask about
tracks in the library. If Ollama is unavailable, the curator falls back to a
local, retrieval-based summary.

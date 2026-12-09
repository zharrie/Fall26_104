
# Music Library and Playlist Builder

## About the Project

For my final project, I decided to make a music library
and playlist builder using Python. I wanted to make
something related to music since it is something I enjoy.

The program allows users to add songs, search for music,
sort songs, create playlists, and view statistics. I also
added an AI assistant that helps users find music based
on what they are looking for.

## Features

- View and add songs
- Search by artist, album, genre, or year
- Sort songs using merge sort
- Create playlists
- Calculate playlist duration
- View music statistics
- Get music recommendations using AI
- Save and load songs from a JSON file
- Continue working when Ollama is turned off

## What You Need

- Python 3
- Ollama (optional if you do not want to use AI)
- qwen3:1.7b model

## How to Run

1. Open the project folder in VS Code.
2. Make sure Python and Ollama are installed.
3. Download the AI model by typing:

   ollama pull qwen3:1.7b

4. Start Ollama by typing:

   ollama serve

5. Open main.py and run the program.
6. Choose an option from the menu.

## Project Files

- main.py - Runs the main menu.
- media.py - Contains the media and song classes.
- library.py - Manages the music library.
- playlist.py - Creates playlists and calculates duration.
- algorithms.py - Handles merge sort.
- rag.py - Finds songs that match the user's question.
- ai_assistant.py - Handles the AI assistant.
- llm_client.py - Connects the program to Ollama.
- music_library.json - Stores all the song information.

## Example Questions to Ask the AI

- Find songs by Bad Bunny.
- Create a 10-minute R&B playlist.
- Find songs from 2022.

## How the AI Works

When the user asks a question, RAG searches through the
music library and finds songs that match the question.
Those songs are then sent to Ollama to create a response.

The AI is told to only use songs from the library and
not make up information. All playlist duration calculations
are done by Python instead of the AI.

## What Happens if Ollama Is Not Running?

If Ollama is turned off, the program will still work.
Instead of getting an AI response, the user will receive
a list of matching songs from the library. This prevents
the program from crashing.

## What I Learned

This project helped me better understand classes,
inheritance, exception handling, JSON files, and merge
sort. I also learned how RAG works and how to connect
an AI model to a Python program.

## AI Disclosure

I used ChatGPT to help me with debugging, 
and understanding concepts I struggled with.
I used Ollama as the AI model for my music assistant.


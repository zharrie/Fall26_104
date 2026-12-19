# MovieMatch – AI-Powered Movie Recommendation System

## Project Overview

MovieMatch is a Python application that helps users discover movies based on their preferences. It combines object-oriented programming, file handling, sorting algorithms, and a local AI model to provide movie recommendations.

The application uses a local CSV database containing 30 movies with unique movie IDs, titles, release years, genres, and descriptions.

## Features

- View all available movies.
- Search movies by genre.
- Sort movies by release year using merge sort.
- Receive AI-powered movie recommendations.
- Add movies to a personal watchlist.
- Save and reload the watchlist using JSON.
- Provide offline recommendations when Ollama is unavailable.
- Handle invalid input and missing files.

## Technologies Used

- Python 3.9.6
- Visual Studio Code
- Ollama
- Qwen3:1.7b local AI model
- CSV and JSON file handling
- Python standard library
- Retrieval-Augmented Generation (RAG)

## Installation and Setup

1. Install Python 3.
2. Install Ollama from https://ollama.com/download.
3. Download the local AI model using:

   `ollama pull qwen3:1.7b`

4. Start Ollama.
5. Open the MovieMatch project folder in VS Code.
6. Run the application using:

   `python3 main.py`

No API keys or paid services are required.

## Project Structure

| File | Purpose |
|---|---|
| main.py | Main menu and user interaction |
| models.py | Movie classes and inheritance |
| manager.py | Movie loading and watchlist management |
| algorithms.py | Merge sort algorithm |
| rag.py | Local movie retrieval |
| llm_client.py | Connection to Ollama |
| ai_assistant.py | AI recommendations and offline fallback |
| data/movies.csv | Local movie database |
| data/watchlist.json | Saved watchlist |
| README.md | Project documentation |
| TESTS.md | Testing documentation |

## Object-Oriented Programming

The application uses a base movie class and two specialized child classes, AnimatedMovie and LiveActionMovie. These classes represent different movie types and demonstrate inheritance and method overriding.

## Sorting Algorithm

MovieMatch uses a manually implemented merge sort algorithm to arrange movies by release year.

Time complexity: O(n log n).

## How AI and RAG Work

1. The user enters a movie preference.
2. Python searches the local movie database.
3. Relevant movie records are retrieved.
4. The retrieved information is supplied to the local AI model.
5. The application displays recommendations with source IDs.

The system is designed to use local movie records rather than rely on the model's general knowledge.

## Sample Question 1

Question: Recommend a science fiction movie about space.

Observed output:

[AI GENERATED - Review before use]

- Interstellar (2014) — Explorers seek a new home for humanity. Source ID: M-004.
- Jurassic Park (1993) — A dinosaur theme park becomes dangerous. Source ID: M-008.
- The Martian (2015) — An astronaut struggles to survive on Mars. Source ID: M-010.

## Sample Question 2

Question: Recommend a comedy movie.

Observed output with Ollama stopped:

[OFFLINE MODE] Local movie recommendations:

- Toy Story — M-001
- The Princess Bride — M-005
- Paddington — M-006
- Notting Hill — M-013

## Sample Question 3

Question: Explain quantum chemistry equations.

Observed output: [Insert actual refusal message from Terminal.]

## Limitations

The database contains only 30 movies. Keyword-based retrieval may occasionally recommend a movie that matches the genre but not the specific theme. AI-generated recommendations should be reviewed before use.

## Future Improvements

- Expand the movie database.
- Add a graphical user interface.
- Include movie ratings.
- Improve recommendation accuracy.
- Add personalized movie preferences.

## Conclusion

MovieMatch demonstrates how Python programming and local artificial intelligence can work together to create a useful movie recommendation system. The application remains functional even when the AI model is unavailable.
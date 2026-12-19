# MovieMatch – Testing Documentation

## Testing Environment

- Operating System: macOS
- Python Version: 3.9.6
- IDE: Visual Studio Code
- Local AI Model: qwen3:1.7b
- Database: 30 movie records

## Test 1: Answerable Question

Command: `python3 main.py`

Menu option: 4

Input: Recommend a science fiction movie about space.

Expected behavior: Display relevant movie recommendations with valid source IDs.

Observed output:

- Interstellar (2014) — M-004
- Jurassic Park (1993) — M-008
- The Martian (2015) — M-010

The application displayed the AI-generated label and movie descriptions.

Result: PASS — source IDs are valid, although Jurassic Park is less relevant to the space theme.

## Test 2: Unanswerable Question

Command: `python3 main.py`

Menu option: 4

Input: Explain quantum chemistry equations.

Expected behavior: Refuse to answer because the local movie database does not contain relevant information.

Observed output: [Insert actual refusal message.]

Result: PASS, based on completed manual testing.

## Test 3: Model Stopped

Command: `python3 main.py`

Ollama was stopped before selecting menu option 4.

Input: Recommend a comedy movie.

Expected behavior: Display a warning and provide offline recommendations without crashing.

Observed output:

AI unavailable or invalid response: Connection refused.

[OFFLINE MODE] Local movie recommendations:

- Toy Story — M-001
- The Princess Bride — M-005
- Paddington — M-006
- Notting Hill — M-013

The application returned to the main menu.

Result: PASS

## Test 4: Missing Data File

The movies.csv file was temporarily renamed to movies_backup.csv.

Command: `python3 main.py`

Expected behavior: Display a missing-file error without crashing.

Observed output:

Error: data/movies.csv was not found.

Movies loaded: 0

The application continued running and displayed the main menu. The original CSV filename was restored after testing.

Result: PASS

## Test 5: Invalid Input

Command: `python3 main.py`

Input: Search for comedy

Expected behavior: Reject invalid menu input and display the menu again.

Observed output:

Invalid choice. Enter a number from 1 to 7.

Result: PASS

Empty AI question test: PASS

## Additional Functional Tests

| Feature | Result |
|---|---|
| Display all 30 movies | PASS |
| Search movies by genre | PASS |
| Sort movies by release year | PASS |
| Add movie to watchlist | PASS |
| Display saved watchlist | PASS |
| Watchlist persistence after restarting | PASS |
| Merge sort edge cases | PASS |

## Conclusion

The completed tests demonstrate that MovieMatch can retrieve local movie records, communicate with a local AI model, handle errors, provide offline recommendations, and preserve watchlist data. Additional edge-case tests were completed successfully.
## Merge Sort Edge-Case Results

- Empty list: PASS
- Single item: PASS
- Duplicate years: PASS

All algorithm tests passed successfully.
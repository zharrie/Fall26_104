# Student Grade Management System

A complete menu-driven Python mini project with fictional student records and a local RAG Study Support Assistant. Based on the general requirements and guides on handout pages 3–12 and the Student Grade Management specification on page 13. Python 3.9+; **standard library only**. No pip packages, API keys, cloud calls, database or vector store.

## Step-by-step VS Code setup

1. Download `Student_Grade_Management.zip` and extract it. Keep the entire folder together, including `data/` and `tests/`.
2. Install Python 3.9 or newer from https://www.python.org/downloads/ if needed. On Windows, enable the installer option to add Python to PATH.
3. Install VS Code from https://code.visualstudio.com/ and its **Python** extension published by Microsoft.
4. In VS Code choose **File → Open Folder**, then choose the extracted `Student_Grade_Management` folder (the folder containing `main.py`).
5. Press Ctrl+Shift+P (Cmd+Shift+P on macOS), choose **Python: Select Interpreter**, and select Python 3.9 or newer.
6. Choose **Terminal → New Terminal**. Check the version:
   - Windows: `py --version`
   - macOS/Linux: `python3 --version`
   Use `python` instead if that is how your installation exposes Python. The examples below use `python`; on macOS/Linux substitute `python3`, or on Windows substitute `py`.
7. Run the fully functional offline version first:

   ```console
   python main.py --offline
   ```

8. Enter `1`, then `gpa`, then `desc` to list students by GPA. Enter `2`, then `S-104` to display a transcript. Enter `8`, then `S-104`, then `Which topics should I review before the final exam?` to use study support. Enter `0` to exit.
9. Verify the project:

   ```console
   python -m unittest discover -s tests -v
   python verify_required.py
   python demo_rag.py --offline
   ```

10. Optional: create a virtual environment with `python -m venv .venv`, then select that interpreter in VS Code. No packages need installing or environment activation if you select the interpreter through VS Code.

## Optional local AI setup

1. Install Ollama for your operating system from https://ollama.com/download. Start the Ollama app/service.
2. In a terminal run:

   ```console
   ollama pull qwen3:1.7b
   ollama run qwen3:1.7b
   ```

3. Ask a short question to confirm the model works. Enter `/bye` to leave its chat, keeping the Ollama service running. `ollama list` lists downloaded model tags. If necessary, start the service in a separate terminal with `ollama serve`.
4. Start this project without the offline flag:

   ```console
   python main.py
   ```

5. Select menu `8` and ask about `S-104`. The application calls only `http://localhost:11434/api/generate`, with `urllib.request`, `stream: false` and `think: false`. HTTP 400 is retried once without `think` for older builds. See the official API: https://docs.ollama.com/api/generate.
6. If your machine cannot run the handout's default model, try the handout's lighter alternative:

   ```console
   ollama pull gemma3:1b
   python main.py --model gemma3:1b
   ```

7. To allow a slower initial model load, run `python main.py --timeout 180`. The default request timeout is 30 seconds. Missing model, stopped service, malformed response and timeout all produce a warning plus a deterministic summary and return to the menu. `--offline` never contacts Ollama.

**Testing disclosure:** Ollama was not installed in the build environment. Configured model tag: `qwen3:1.7b`; no real model inference was performed. Actual offline outputs, actual refused loopback connections and a local HTTP fixture were tested. Missing-model HTTP 404, timeout and legacy HTTP 400 retry were tested with injected transport responses. The HTTP fixture verifies the request/response path, not model quality. Run the live-model demo below on your own computer if available; the handout explicitly permits offline fallback when a model cannot run.

## Menu and persistence

| Choice | Operation |
|---|---|
| 1 | List students, handwritten merge sort by ID/name/GPA, ascending/descending |
| 2 | Find and display a student including dated course grades |
| 3 | Add an Undergraduate with major or Graduate with thesis topic |
| 4 | Remove a student after confirmation |
| 5 | Add a unique course grade with score, credits and assessment date |
| 6 | Remove a course grade (then use 5 to replace it) |
| 7 | Class averages computed in Python |
| 8 | Ask a natural-language study question for one selected student |
| 9 | Reload repaired student data |
| 0 | Exit; all successful mutations have already been saved |

Student IDs use `S-` plus 3–6 digits. Scores are finite numbers from 0 to 100; credits are finite numbers from 0.5 to 30. Booleans, NaN and infinity are rejected. Dates must be real ISO dates `YYYY-MM-DD`. One final course mark per student/course is stored; remove and re-add to correct a grade. Custom course codes are allowed; add a matching topic in topics.json if study guidance is needed. A course without a topic never gets invented practice advice.

Successful changes use atomic JSON replacement before updating in-memory records. Restart loads `students.json` as the single source of truth. A failed save leaves the in-memory collection unchanged. Missing, corrupt or invalid student data produces a named error and disables saving, protecting the original file. Repair/restore it and select `9`. An intentionally empty collection is a valid JSON list `[]`; it is never silently substituted over a broken file. Topic-file problems affect study support only; core operations remain available. Back up your data before experimenting.

## Grading policy (explicit project assumptions)

- A ≥90 = 4.0, B ≥80 = 3.0, C ≥70 = 2.0, D ≥60 = 1.0, F <60 = 0.0.
- GPA = sum(course grade points × course credits) / sum(credits), rounded to 2 decimals. This is a project policy, not an official institutional grading scale.
- Student average = credit-weighted score average. PASS means every recorded course is at least 60. Scores below 70 identify weak courses. With no grades, status is NO GRADES, average is None and displayed GPA is 0.00.
- Class mean score is the arithmetic mean of graded students' weighted averages; mean GPA is the mean of their reported GPAs. Ungraded students are excluded. Empty class reports None, not a fabricated average.
- Undergraduate and Graduate add major/thesis topic and meaningfully override summary and serialization. Both use the same transparent grading policy.

## Retrieval and grounding

The assistant accepts exactly one ID from the selected student and/or question. Conflicting IDs are rejected. It obtains the current selected student's Python facts from the manager (successful updates are already persisted), filters topics to that student's enrolled courses, ranks topic **values** by keyword overlap, then uses lower score and topic code as deterministic tie-breaks. Broad review questions prioritize weak courses after keyword ties. At most four total records are used by default: the selected student and up to three topics (fewer are possible). The hard cap is five. A 6,000-character context cap only cites records actually retained.

The student's source ID is `student_id`; each topic's ID is `topic_code`. GPA, weighted averages, status and weak-course lists are computed by Python before generation. The prompt forbids external facts and arithmetic, uses the `NOT_IN_SOURCES` refusal sentinel, and treats question/source text as untrusted data. Unknown IDs, multiple students, missing courses, clearly absent personal/future information and unrelated questions are handled without asking the model to invent an answer. Model responses are labeled **AI generated – review before use**, followed by the actual retrieved IDs. Python facts are printed separately so the GPA is auditable. Unknown source IDs and explicit inconsistent GPA statements trigger fallback.

No text-based guard can prove every statement a small language model produces. Inspect live generated prose against the cited records; additional uncited or indirect numeric claims may still be wrong. The deterministic offline summary copies stored topic advice and Python facts, has no model-generated prose, and is labeled accordingly. A student with all scores ≥70 gets an honest positive summary. A student with no grades gets an explicit empty-history summary.

## Files

```text
Student_Grade_Management/
  main.py                 thin entry point and flags
  cli.py                  validated menu
  models.py               Student, Undergraduate, Graduate, calculations
  manager.py              GradeManager, CRUD, reporting and persistence
  exceptions.py           custom domain and data exceptions
  file_handler.py         specific file errors and atomic JSON writes
  algorithms.py           stable handwritten merge sort, O(n log n)
  rag.py                  filter/rank, context cap, offline summary
  llm_client.py           standard-library local Ollama HTTP client
  ai_assistant.py          prompt rules, refusal and graceful fallback
  demo_rag.py              three sample questions
  verify_required.py       five reproducible handout scenarios
  data/students.json      16 fictional students (10 undergraduate, 6 graduate)
  data/topics.json        six course descriptions and practice suggestions
  tests/test_project.py   11 automated tests, many edge cases
  README.md
  TESTS.md
  REQUIREMENTS.md
  DEMO.md
```

Students JSON is a list of objects with `student_id`, `name`, `kind`, `grades` and `major` or `thesis_topic`. A grade has `course`, `score`, `credits`, `assessed_on`. Topics JSON is a list of objects with unique `topic_code`, `description`, `practice`. Keep IDs stable when editing or sorting. All names and academic histories are fictional; no real student information belongs in these files.

## Three sample questions and actual output

Captured with `python demo_rag.py --offline` on 2026-11-11, using bundled data:

```text
Question: Which topics should S-104 review before the final exam?
[offline mode - explicitly selected]
[Deterministic offline summary - no AI generation]
S-104 | Morgan Reed | GPA 1.33 | Average 68.33 | FAIL
Review: CS-101, MATH-101
[CS-101] Python foundations: variables, loops, functions and validation. Practice: Trace loops, write input checks and solve five function exercises.
[MATH-101] Algebra: equations, functions and graphs. Practice: Solve linear equations and graph three functions, checking each substitution.
[ENG-101] Academic writing: thesis statements, paragraphs and evidence. Practice: Revise one paragraph and connect each claim to supporting evidence.
Sources used: S-104, CS-101, MATH-101, ENG-101

Question: Summarise S-102's strengths and weaknesses in one paragraph.
[offline mode - explicitly selected]
[Deterministic offline summary - no AI generation]
S-102 | Jordan Vale | GPA 3.67 | Average 91.67 | PASS
No weak topics; all course scores are at least 70.
[ENG-101] Academic writing: thesis statements, paragraphs and evidence. Practice: Revise one paragraph and connect each claim to supporting evidence.
[MATH-101] Algebra: equations, functions and graphs. Practice: Solve linear equations and graph three functions, checking each substitution.
[CS-101] Python foundations: variables, loops, functions and validation. Practice: Trace loops, write input checks and solve five function exercises.
Sources used: S-102, ENG-101, MATH-101, CS-101

Question: Which topics should S-999 review?
The local files do not contain enough information to answer that. Unknown student. Sources used: none
```

## Troubleshooting

- `python` not found: use `python3` on macOS/Linux or `py` on Windows, and select the correct VS Code interpreter.
- File/module not found: open the extracted project folder and run from the folder containing main.py. Data paths are relative to the program, so main.py also runs from another working directory.
- Missing/corrupt JSON: restore a clean copy from the ZIP or repair the named file, then choose `9`. Do not delete a broken file hoping for a silent reset.
- Permission denied: move the extracted project to a writable folder or adjust its permissions; do not run as administrator just to bypass the issue.
- Connection refused: start Ollama; HTTP 404/missing model: run `ollama pull qwen3:1.7b`; slow generation: increase `--timeout` or choose the lighter model. Offline mode always works without Ollama.
- Port binding tests restricted by your environment: allow local loopback connections for the HTTP integration tests. No external server is needed.

## Academic honesty

This project was generated with assistance from OpenAI Codex for implementation, sample data, documentation and tests. Review and adapt it under your course's AI-use policy. Be ready to explain every class, calculation, persistence decision, exception and the merge-sort/RAG logic line by line. Do not claim unperformed model tests or claim this generated work was entirely unaided.

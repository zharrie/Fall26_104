# Six-minute demonstration script

Use a backup copy of the extracted project so demo changes do not alter your original data. Read and understand the implementation before presenting it.

1. **0:00–1:00 — Architecture.** Show main.py and the module layout. Explain Student, Undergraduate and Graduate and the summary overrides. State that all records are fictional.
2. **1:00–2:00 — Core operations.** Run `python main.py --offline`. List by GPA descending. Find S-104. Add S-900 as an undergraduate, then add CS-101 with score 90, 3 credits and date 2026-11-01. Show GPA 4.00. Restart and find S-900 to prove persistence. Remove it afterward.
3. **2:00–2:45 — Algorithm and exceptions.** Point to the merge step and stable ties. Explain O(n log n). Enter abc, then try a score of 101 or duplicate student ID; show the readable errors and running menu.
4. **2:45–4:00 — Grounded study support.** If Ollama is available, restart without --offline and ask about S-104. Show Python GPA 1.33, weak CS-101/MATH-101, retrieved IDs and AI label. Open the corresponding student/topic records and compare the claims. If no model is available, explicitly demonstrate the allowed deterministic fallback and do not call its output model-generated.
5. **4:00–4:45 — Honest answers.** Ask about S-102: all scores are at least 70, so there are no weak topics. Ask about S-999: the assistant refuses and invents nothing.
6. **4:45–5:30 — Graceful degradation.** Fully quit the local Ollama service if installed. Ask again, show the warning/offline summary, then use menu 7 to prove the app still works. Without Ollama installed, run verify_required.py to show the actual refused-connection scenario.
7. **5:30–6:00 — Evidence.** Show TESTS.md and run `python -m unittest discover -s tests -v`. Explain that corrupt JSON is protected from accidental overwrite and that temporary data keeps tests safe. Disclose Codex assistance and be ready to explain any line.

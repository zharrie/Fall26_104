# Observed tests

Executed on 2026-11-11 with Python 3.9.6 on macOS. Every data-changing test uses a temporary copy. No Ollama executable/model was installed. Offline answers are real captured output; the stopped-service scenario uses a real refused local connection rather than quitting an installed service. A separate live local HTTP fixture tests urllib end to end. It does not simulate real LLM intelligence.

## Five required handout tests

Run all five scenarios with `python verify_required.py`. Repeated menu headings are omitted by that script; the printed result lines below are observed output. Temporary directory names will differ between runs.

| Test | Command / input | Expected behavior |
|---|---|---|
| 1 Answerable | `python demo_rag.py --offline`, first question | S-104 facts and practice, GPA 1.33, citations to actual records |
| 2 Unanswerable | Same command, S-999 question | Refusal, no invented student or sources |
| 3 Model stopped | `python verify_required.py`, test 3 | Actual connection refusal, clear warning, deterministic summary; class-average menu operation and exit still work |
| 4 Missing/corrupt | Same command, test 4 | Specific file name and cause, no traceback; no overwrite |
| 5 Invalid input | Same command, test 5: abc, 99, empty question | Re-prompt and clean exit |

Observed output from `python verify_required.py`:

```text
TEST 1: ANSWERABLE (explicit offline mode)
[offline mode - explicitly selected]
[Deterministic offline summary - no AI generation]
S-104 | Morgan Reed | GPA 1.33 | Average 68.33 | FAIL
Review: CS-101, MATH-101
[CS-101] Python foundations: variables, loops, functions and validation. Practice: Trace loops, write input checks and solve five function exercises.
[MATH-101] Algebra: equations, functions and graphs. Practice: Solve linear equations and graph three functions, checking each substitution.
[ENG-101] Academic writing: thesis statements, paragraphs and evidence. Practice: Revise one paragraph and connect each claim to supporting evidence.
Sources used: S-104, CS-101, MATH-101, ENG-101

TEST 2: UNANSWERABLE
The local files do not contain enough information to answer that. Unknown student. Sources used: none

TEST 3: MODEL STOPPED equivalent: real connection refusal on non-listening loopback port
Loaded 16 fictional students.
[warning] Local model unavailable (URLError). Using deterministic offline summary.
[Deterministic offline summary - no AI generation]
S-104 | Morgan Reed | GPA 1.33 | Average 68.33 | FAIL
Review: CS-101, MATH-101
[CS-101] Python foundations: variables, loops, functions and validation. Practice: Trace loops, write input checks and solve five function exercises.
[MATH-101] Algebra: equations, functions and graphs. Practice: Solve linear equations and graph three functions, checking each substitution.
[ENG-101] Academic writing: thesis statements, paragraphs and evidence. Practice: Revise one paragraph and connect each claim to supporting evidence.
Sources used: S-104, CS-101, MATH-101, ENG-101
{'students_with_grades': 16, 'mean_gpa': 2.5, 'mean_score': 79.0}
Goodbye. All successful changes were saved.

TEST 4: MISSING / CORRUPT DATA (temporary copies)
Missing data file: /var/folders/mm/rjy6t2sn1mjdyp4yx8wbj4080000gn/T/tmp75w2lwrd/students.json. Restore it or create a valid JSON list [].
Goodbye. All successful changes were saved.
Corrupt JSON in /var/folders/mm/rjy6t2sn1mjdyp4yx8wbj4080000gn/T/tmp75w2lwrd/students.json: line 1, column 3. Repair the file; it was not overwritten.
Goodbye. All successful changes were saved.

TEST 5: INVALID INPUT (abc, 99, empty question, then exit)
Loaded 16 fictional students.
Invalid choice. Enter a number from 0 to 9.
Invalid choice. Enter a number from 0 to 9.
Please enter a question. Sources used: none
Goodbye. All successful changes were saved.
```

## Automated regression suite

Command: `python -m unittest discover -s tests -v`

Expected: all 11 tests pass. Observed output:

```text
test_01_answerable_and_five_retrieval_queries (test_project.ProjectTests) ... ok
test_02_unanswerable (test_project.ProjectTests) ... ok
test_03_model_stopped_and_menu_continues (test_project.ProjectTests) ... ok
test_04_missing_corrupt_and_schema_data (test_project.ProjectTests) ... ok
test_05_invalid_input (test_project.ProjectTests) ... ok
test_context_and_guardrails (test_project.ProjectTests) ... ok
test_crud_roundtrip_and_save_failure_rollback (test_project.ProjectTests) ... ok
test_gpa_validation_inheritance (test_project.ProjectTests) ... ok
test_merge_sort_edge_cases_stability (test_project.ProjectTests) ... ok
test_real_local_http_transport (test_project.ProjectTests) ... ok
test_transport_http_missing_timeout_malformed_and_retry (test_project.ProjectTests) ... ok

----------------------------------------------------------------------
Ran 11 tests in 0.665s

OK
```

Coverage includes five retrieval questions, unknown student/course and unrelated query refusal, no-weak-topics behavior, actual connection refusal plus menu recovery, empty/invalid input, missing/corrupt/schema-invalid JSON, permission error messages, weighted GPA, impossible date, nonfinite grades, both subclasses, merge-sort empty/single/duplicate/stable/descending cases, add/grade/delete/restart round-trip, save-failure rollback, context cap, conflicting student IDs, unknown model citations and inconsistent GPA fallback. Timeout, HTTP 404, HTTP 400 legacy retry and malformed model responses use mocked transport outcomes. The HTTP success fixture uses a real local server and checks the JSON request; it is explicitly not a real model test.

## Live Ollama verification on your computer

These are additional steps to run locally, **not claimed as observed here**:

1. Start Ollama; `ollama pull qwen3:1.7b`; run `python main.py`. Select `8`, `S-104`, and `Which topics should I review?`. Confirm AI label, Python GPA 1.33 and real citations. Compare every generated claim to data files.
2. Ask `Which topics should S-999 review?`; confirm refusal.
3. Fully quit the Ollama application/service, not just `ollama stop` (which can leave the API running and able to reload the model). Ask again, then choose `7` and `0`. Expect warning, offline output, class report and clean exit.
4. Use `python main.py --model deliberately-missing-model` to observe actual missing-model fallback without downloading that tag.
5. If a real model is available, `python main.py --timeout 0.001` can exercise a real timeout, although timing depends on the machine. Automated tests inject TimeoutError reliably.

After any edits, re-run the suite and review live-model answers if you use AI mode in your demo.

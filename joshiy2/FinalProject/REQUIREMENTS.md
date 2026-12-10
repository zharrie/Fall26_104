# Handout requirements map

Source: Final_Mini_Project_Handout (1).pdf, particularly physical pages 3–13. The handout is not redistributed in this ZIP.

| Requirement | Implementation / evidence |
|---|---|
| Base plus two specialized children | models.py: Student, Undergraduate.major, Graduate.thesis_topic; overridden summary/to_dict |
| Add grade, GPA, formatted record | Student.add_grade/gpa/display; documented credit-weighted scale |
| Manager add/remove/find/class average | manager.py: GradeManager; menu 2–7 |
| Modular core and thin entry point | main.py; cli/models/manager/file_handler/algorithms; AI separate |
| JSON persistence across restart | atomic mutation saves; manager.load; round-trip test |
| Invalid grade, duplicate, unknown custom errors | exceptions.py; negative, >100, NaN, duplicate ID and lookup tests |
| Separate file exception handling | FileNotFoundError, JSONDecodeError, PermissionError, ValueError; file names in messages |
| Own sort with complexity | algorithms.merge_sort; menu 1; empty/single/duplicates/stability tests |
| Validated menu | cli.py; invalid text/choice/direction/date/value; EOF and Ctrl+C handled |
| Natural language study question | menu 8 and ai_assistant.ask |
| Student record + topics source | selected student's courses/grades/dates and data/topics.json |
| Filter then rank, top 3–5 | selected student; enrolled topics; keyword values; default k=4, maximum 5 |
| Stable citations | student_id and topic_code, only context-retained sources |
| Python owns arithmetic | GPA, weighted average, status, weak list, class averages computed before prompt |
| Grounded prompt and refusal sentinel | ai_assistant.RULES; NOT_IN_SOURCES; unknown-ID and no-match refusals |
| AI label and source IDs | AI-generated/review label; deterministic fallback separately labeled |
| Stopped/missing/timeout fallback | real refused HTTP integration; injected 404/TimeoutError regression tests |
| No invented transcript; positive strong-student summary | S-999 refusal; S-102 no weak topics test |
| 15+ fictional records | 16 student records, 48 grade entries; six topics |
| README actual examples and setup | README.md, three captured offline outputs and live-mode instructions |
| Five observed required tests | TESTS.md and verify_required.py |
| 5–7-minute demonstration | DEMO.md |
| Standard library only | all runtime/test imports from Python standard library; no requirements install |

The only environment-dependent demonstration still requiring the user's computer is live Ollama inference. The handout's mandatory fallback has been exercised and captured. Prompt rules and lightweight output checks do not guarantee arbitrary LLM prose is factually correct; review the sources as instructed.

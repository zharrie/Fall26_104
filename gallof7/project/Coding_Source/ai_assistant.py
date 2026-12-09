import llm_client                             # talks to Ollama
import rag                                    # finds tracks and builds the prompt


# Answers a question about the library. Returns (answer text, tracks used).
def ask(question, items):
    """Retrieve matching tracks, ask the model, and always return an answer."""
    if question.strip() == "":                # nothing typed
        return "Please enter a question.", []

    found = rag.retrieve(question, items)     # step 1: Python finds the tracks
    if len(found) == 0:                       # nothing matched, so the AI is never called
        return "Nothing in your library matches that, so I can't answer.", []

    prompt = rag.build_prompt(question, found)
    try:
        answer = llm_client.generate(prompt)  # step 2: the model writes the answer
    except llm_client.LLMUnavailable as error:
        print("[warning]", error, "- using the offline summary")
        return rag.offline_answer(question, found), found
        cleaned_lines = []                        # remove any "Sources used" line the model wrote
    for line in answer.split("\n"):
        if not line.strip().lower().startswith("sources used"):
            cleaned_lines.append(line)
    answer = "\n".join(cleaned_lines).strip()

    if "NOT_IN_SOURCES" in answer:            # the model said the tracks don't cover it
        return "The library does not contain enough information to answer that.", []

    ids = []                                  # step 3: list the IDs Python retrieved
    for item in found:
        ids.append(item.track_id)
    return answer + "\n\n[AI generated - review before use]\nSources: " + ", ".join(ids), found
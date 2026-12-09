import llm_client
import rag

def ask(question, records, id_field="item_id", k=4):
    """return (answer_text, retrieved_records). Never raises."""
    if not question or not question.strip():
        return "Please enter a question.", []

    hits = rag.retrieve(question, records, k=4)
    if not hits:
        return "No matching records were found in the local files.", []


    prompt = rag.PROMPT_TEMPLATE.format(question=question.strip(), 
                                        context=rag.build_context(hits, id_field))

    try:
        answer = llm_client.generate(prompt)
    except llm_client.LLMUnavailable as exc:
        print(f"[warning] {exc} - using offline summary")
        return rag.offline_answer(question, hits, id_field), hits


    if "NOT_IN_SOURCES" in answer:
        answer = "The local files do not contain enough information to answer that."

    ids = ", ".join(str(r.get(id_field, "?")) for r in hits)
    return f"{answer}{chr(10)}{chr(10)}[AI generated - review before use] Sources: {ids}", hits
if __package__:
    from . import llm_client, rag
else:
    import llm_client
    import rag


def ask(question, records, id_field="track_id", k=5):
    if not question or not question.strip():
        return "Please enter a question.", []

    hits = rag.retrieve(question, records, k=k)
    if not hits:
        return "No matching tracks were found in your local library.", []

    prompt = rag.PROMPT_TEMPLATE.format(
        question=question.strip(),
        facts=rag.compute_facts(hits),
        context=rag.build_context(hits, id_field),
    )

    try:
        answer = llm_client.generate(prompt)
    except llm_client.LLMUnavailable as exc:
        print(f"[warning] {exc} - using offline summary")
        return rag.offline_answer(question, hits, id_field), hits

    if "NOT_IN_SOURCES" in answer:
        answer = "Your local library does not contain enough matching tracks to answer that."

    ids = ", ".join(str(r.get(id_field, "?")) for r in hits)
    return f"{answer}\n\n[AI generated - review before use] Sources: {ids}", hits

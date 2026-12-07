MAX_CONTENT_CHARS = 4000 

PROMPT_TEMPLATE = """You answer questionsb for a Python class project.

Rules:
1. Use ONLY the numbered sources below. NEver invent records, names or numbers.
2. If the sources do not contain the answer, replay exactly: NOT_IN_SOURCES
3. Finish with one line: "Sources used: <comma separated ids>"

Question: {question}

Sources:
{context}
"""

def build_context(records, id_field="id"):
    blocks, used = [], 0
    for record in records:
        source_id = record.get(id_field, "?")
        fields = []
        for key, value in record.items():
            fields.append(f"{key}: {value}")
        block = f"[Source {source_id}] " + ", ".join(fields)

        if used + len(block) > MAX_CONTENT_CHARS:
            break

        blocks.append(block)
        used += len(block)
    return "\n".join(blocks)

def offline_answer(question, records, id_field="id"):
    """Deterministic fallback so the feature still works with no model."""
    lines = ["[offline mode - local AI model not available]",
             f"Question: {question}",
             f"{len(records)} matching local record(s):"]

    for record in records:
        lines.append(
            f"- [{record.get(id_field, "?")}] "
            f"{record.get("title", "Unknown")}"
        )
    
    return "\n".join(lines)
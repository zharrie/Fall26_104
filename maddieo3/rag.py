import json
import re

STOPWORDS = {"the","and","for","with","what","which","how","are","from","that",
                "this","show","list","give","find","tell","please","about","have"}

def terms(value):
    """Return a set of normalized words from the input value."""
    words = re.findall(r"[a-z0-9]+", str(value).lower())
    return {w for w in words if len(w) > 2 and w not in STOPWORDS}

def search_text(record):
    # Values only - never the field names. Otherwise a question containing
    # "minutes" matches every record that has a "minutes" field and ranking breaks.
    if isinstance(record, dict):
        return " ".join(json.dumps(v, default=str) for v in record.values())
    return json.dumps(record, default=str)

def retrieve(question, records, k=4):
    '''Return the k records with the most keyword overlap. O(n) per question.'''
    query = terms(question)
    scored = [(len(query & terms(search_text(r))), r) for r in records]
    scored = [pair for pair in scored if pair[0] > 0]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [record for _score, record in scored[:k]]

"""
RAG: Retrieval Augmented Generation

Generate a prompt for a question answering model based on a set of records. 
The prompt includes the question, a set of rules, and a context built from the records.


Question: {question}
    - Sources: User input from GUI/CMD

Rules:
    - Sources: Predefined and included in the prompt template

Context: Built from the records, up to a maximum character limit.

"""

PROMPT_TEMPLATE = """You answer questionsb for a Python class project.

Rules:
1. Use ONLY the numbered sources below. NEver invent records, names or numbers.
2. If the sources do not contain the answer, replay exactly: NOT_IN_SOURCES
3. Finish with one line: "Sources used: <comma separated ids>"

Question: {question}

Sources:
{context}
"""

# Controls:
MAX_CONTENT_CHARS = 4000        # Maximum number of characters to include in the context string.
source_id_field = "item_id"     # Source ID field as defined in page 14, table 1 "Source ID field"

"""
item_id field utilized as unique identifier for each record.
"""

# Generate: Build a context string from the records, up to the max character limit.
def build_context(records, id_field=source_id_field):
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

# Defining a fallback function for offline mode when the local AI model is not available.
def offline_answer(question, records, id_field=source_id_field):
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
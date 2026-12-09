from AI import AI
import json
import re

MAX_CONTEXT_CHARS = 4000

PROMPT_TEMPLATE = """You are an expert AI Reorder Assistant for an inventory management system.
Your role is to analyze the provided inventory and supplier records to answer the user's question clearly and helpfully.

Rules:
1. Use ONLY the numbered sources below. Never invent SKUs, quantities, suppliers, prices, or lead times.
2. If the sources do not contain enough information to answer the question, reply exactly: NOT_IN_SOURCES
3. Python has already calculated all reorder quantities and thresholds. Do not perform your own arithmetic.
4. Finish your response with one line: "Sources used: <comma separated SKUs or supplier codes>"

Question: {question}

Sources:
{context}
"""

STOPWORDS = {
    "the", "and", "for", "with", "what", "which", "how", "are", "from",
    "that", "this", "show", "list", "give", "find", "tell", "please", "about"
}

GLOBAL_WORDS = {
    "highest", "lowest", "most", "least", "max", "min", "total", "sum", "all"
}


def _clean_words(text: str) -> set:
    words = re.findall(r"[a-z0-9_-]+", str(text).lower())
    return {w for w in words if len(w) > 2 and w not in STOPWORDS}


def _record_values_text(record: dict) -> str:
    """Join only record values (not field names) so keys don't skew matching."""
    parts = []
    for value in record.values():
        if isinstance(value, dict):
            parts.append(" ".join(str(v) for v in value.values()))
        elif isinstance(value, list):
            parts.append(" ".join(str(v) for v in value))
        else:
            parts.append(str(value))
    return " ".join(parts)


def build_context(records, id_field="sku"):
    blocks = []
    used = 0
    for record in records:
        source_id = record.get(id_field, "?")
        block = f"[Source {source_id}] {json.dumps(record, default=str)}"
        if used + len(block) > MAX_CONTEXT_CHARS:
            break
        blocks.append(block)
        used += len(block)
    return "\n".join(blocks)


def offline_answer(question, records, id_field="sku"):
    lines = [
        "[OFFLINE MODE: Local AI model not available or timed out]",
        f"Question: {question}",
        f"{len(records)} matching reorder record(s) found:"
    ]
    for r in records:
        lines.append(f" - [{r.get(id_field, '?')}] {json.dumps(r, default=str)}")
    return "\n".join(lines)


class ReorderAssistant:
    def __init__(self, ai_client: AI):
        self.ai = ai_client

    def ask(self, question, records, id_field="sku", k=4):
        """Returns (answer_text, retrieved_records)"""
        if not question or not question.strip():
            return "Please enter a valid question.", []

        if not records:
            return "No matching inventory records were found.", []

        clean_q = question.strip()
        raw_words = {w.strip("?!.,").lower() for w in clean_q.split()}

        # For highest/lowest/most/least/total questions, include all records (capped by build_context)
        if raw_words & GLOBAL_WORDS:
            hits = list(records)
        else:
            query_terms = _clean_words(clean_q)
            scored = []
            for r in records:
                text_blob = _record_values_text(r)
                score = sum(2 for term in query_terms if term in _clean_words(text_blob))
                scored.append((score, r))

            scored.sort(key=lambda item: item[0], reverse=True)
            hits = [r for score, r in scored if score > 0][:k]

        if not hits:
            return "No matching inventory records were found.", []

        context = build_context(hits, id_field=id_field)
        prompt = PROMPT_TEMPLATE.format(question=clean_q, context=context)

        try:
            # use_history=False keeps old source prompts from polluting later questions
            answer = self.ai.ai_response(prompt=prompt, use_history=False)
        except Exception as exc:
            print(f"[WARNING] Local AI unavailable ({exc}), using offline summary.")
            return offline_answer(clean_q, hits, id_field=id_field), hits

        if not answer or "NOT_IN_SOURCES" in answer:
            answer = "The local inventory records do not contain enough information to answer that."

        ids = ", ".join(str(r.get(id_field, "?")) for r in hits)
        formatted_output = f"{answer}\n\n[AI generated review before use] Sources: {ids}"
        return formatted_output, hits
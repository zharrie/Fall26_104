import json
import re

if __package__:
    from .media import format_duration
else:
    from media import format_duration

MAX_CONTEXT_CHARS = 4000
STOPWORDS = {
    "the", "and", "for", "with", "what", "which", "how", "are", "from", "that",
    "this", "show", "list", "give", "find", "tell", "please", "about", "have",
    "build", "suggest", "playlist", "tracks", "songs", "minutes", "minute"
}
KNOWN_GENRES = {"rock", "electronic", "folk", "ambient", "pop", "jazz", "classical", "lo-fi"}

PROMPT_TEMPLATE = """You are an AI Playlist Curator for a Python music library project.
Rules:
1. Use ONLY the numbered sources and Python-computed facts below.
2. Never invent tracks, artists, years, or durations.
3. Do NOT calculate durations yourself; use the exact Python total duration provided.
4. If the sources do not contain matching tracks, reply exactly: NOT_IN_SOURCES
5. Finish with one line: "Sources used: <comma separated track_ids>"

Question: {question}

Python-Computed Facts:
{facts}

Sources:
{context}
"""


def terms(value):
    words = re.findall(r"[a-z0-9]+", str(value).lower())
    return {w for w in words if len(w) > 2 and w not in STOPWORDS}


def search_text(record):
    if isinstance(record, dict):
        return " ".join(json.dumps(v, default=str) for v in record.values())
    return json.dumps(record, default=str)


def prefilter(question, records):
    q = question.lower()
    filtered = list(records)

    decade_match = re.search(r"\b(19\d0|20\d0)s\b", q)
    if decade_match:
        start_year = int(decade_match.group(1))
        filtered = [r for r in filtered if isinstance(r.get("year"), int) and start_year <= r["year"] < start_year + 10]

    matched_genres = {g for g in KNOWN_GENRES if re.search(rf"\b{re.escape(g)}\b", q)}
    if matched_genres:
        filtered = [r for r in filtered if str(r.get("genre", "")).lower() in matched_genres]

    return filtered


def retrieve(question, records, k=5):
    candidates = prefilter(question, records)
    query = terms(question)

    scored = []
    for rec in candidates:
        score = len(query & terms(search_text(rec)))
        if score > 0:
            scored.append((score, rec))

    scored.sort(key=lambda pair: pair[0], reverse=True)

    mins_match = re.search(r"(\d+)\s*-?\s*min", question.lower())
    max_seconds = int(mins_match.group(1)) * 60 if mins_match else None

    selected = []
    seen_ids = set()
    running_seconds = 0

    for _score, rec in scored:
        tid = rec.get("track_id")
        if tid in seen_ids:
            continue
        dur = int(rec.get("duration", 0))
        if max_seconds and selected and running_seconds + dur > max_seconds:
            continue
        selected.append(rec)
        seen_ids.add(tid)
        running_seconds += dur
        if len(selected) >= k:
            break

    return selected


def compute_facts(hits):
    total_sec = sum(int(r.get("duration", 0)) for r in hits)
    return f"- Track count: {len(hits)}\n- Exact Python total duration: {format_duration(total_sec)} ({total_sec} seconds)"


def build_context(records, id_field="track_id"):
    blocks = []
    used = 0
    for rec in records:
        sid = rec.get(id_field, "?")
        block = f"[Source {sid}] {json.dumps(rec, default=str)}"
        if used + len(block) > MAX_CONTEXT_CHARS:
            break
        blocks.append(block)
        used += len(block)
    return "\n".join(blocks)


def offline_answer(question, records, id_field="track_id"):
    total_sec = sum(int(r.get("duration", 0)) for r in records)
    lines = [
        "[offline mode - local AI model not available]",
        f"Question: {question}",
        f"{len(records)} matching local track(s) | Python Total Duration: {format_duration(total_sec)}:",
    ]
    for r in records:
        tid = r.get(id_field, "?")
        title = r.get("title", "Unknown")
        artist = r.get("artist", r.get("show", "Unknown"))
        dur = format_duration(r.get("duration", 0))
        lines.append(f"  - [{tid}] {title} — {artist} ({dur})")
    return "\n".join(lines)

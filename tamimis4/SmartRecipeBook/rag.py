import json 
import re 
MAX_CONTEXT_CHARS = 4000

def tokenize(text):
    return set(re.findall(r"\w+", text.lower()))

def retrieve(question, records, k=4):
    words = tokenize(question)
    scored = []
    for record in records: 
        text = json.dumps(record)
        score = len(words & tokenize(text))
        scored.append((score, record))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [record for score, record in scored[:k] if score > 0]

def build_context(records): 
    context = json.dumps(records, indent=2)
    return context[:MAX_CONTEXT_CHARS]

def offline_response(question, records):
    matches = retrieve(question, records)
    if not matches: 
        return "No matching recipes found."
    lines = ["Here are some matching recipes:"]
    for record in matches:
        lines.append(
            f"- {record['name']} ({record['minutes']} minutes)"
            )
    return "\n".join(lines)
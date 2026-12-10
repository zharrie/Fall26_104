"""Student filter first, then keyword ranking of enrolled course topics."""
import json
import re
from algorithms import merge_sort
STOP = set('the and for with what which how are from that this show list give find tell please about have should before final exam review topics student summarise summarize strengths weaknesses'.split())
def terms(value):
    if isinstance(value, dict):
        return set().union(*(terms(v) for v in value.values())) if value else set()
    if isinstance(value, list):
        return set().union(*(terms(v) for v in value)) if value else set()
    return {w for w in re.findall(r'[a-z0-9]+', str(value).lower()) if len(w)>2 and w not in STOP}

def retrieve(question, student, topics, k=4):
    """Filter enrolled courses then rank; O(t log t), at most five total records."""
    facts = student.facts()
    enrolled = {g['course'] for g in student.grades}
    candidates = [t for t in topics if t['topic_code'] in enrolled]
    query = terms(question)
    scores = {g['course']: g['score'] for g in student.grades}
    ranked = merge_sort(candidates, key=lambda t: (-len(query & terms(t)), scores[t['topic_code']], t['topic_code']))
    broad = bool(re.search(r'review|study|strength|weak|summari|gpa|average|grade|course|pass|fail|topic', question, re.I))
    relevant = [t for t in ranked if broad or query & terms(t)]
    if not broad and not relevant:
        return []
    records = [dict(facts, source_id=student.student_id)]
    records += [dict(t, source_id=t['topic_code']) for t in relevant[:max(0,min(k,5)-1)]]
    return records

def build_context(records, limit=6000):
    kept, blocks, size = [], [], 0
    for record in records:
        block = '[Source ' + record['source_id'] + '] ' + json.dumps(record, ensure_ascii=True)
        if size + len(block) > limit:
            break
        kept.append(record); blocks.append(block); size += len(block)
    return '\n'.join(blocks), kept

def offline_answer(records):
    facts = records[0]
    lines = [f"{facts['student_id']} | {facts['name']} | GPA {facts['gpa']} | Average {facts['average']} | {facts['status']}", facts['study_summary']]
    for topic in records[1:]:
        lines.append(f"[{topic['topic_code']}] {topic['description']} Practice: {topic['practice']}")
    return '\n'.join(lines)

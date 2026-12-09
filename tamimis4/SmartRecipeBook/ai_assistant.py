from llm_client import generate, LLMUavailable 
from rag import retrieve, build_context, offline_response
import ollama
# testing

def ask_assistant(question, recipes):
    records = [r.to_dict() for r in recipes]
    matches = retrieve(question, records)
    context = build_context(matches)

    prompt = (
        "You are a helpful recipe assistant.\n"
        "Use the following recipe information.\n"
        f"{context}\n"
        f"Question: {question}\n"
        "Answer clearly and briefly."
    )

    try: 
        return generate(prompt)
    except LLMUavailable:
        return offline_response(question, records)
    
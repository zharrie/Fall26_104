import json
from llm_client import generate, LLMUnavailable
from rag import retrieve, build_context, offline_answer


def ask(question, movies):

    if not question.strip():
        return "Please enter a movie preference."

    matches = retrieve(question, movies)

    if not matches:
        return "No matching movies found in the local database."

    context = build_context(matches)

    prompt = f"""
You are the MovieMatch recommendation assistant.

Use ONLY the supplied movie records.
Select up to three movies matching the user preference.
Do not invent any information.

Return ONLY a JSON list of selected movie IDs.
Example: ["M-001", "M-002"]

If the records are insufficient, return NOT_IN_SOURCES.

User preference:
{question}

Movie records:
{context}
"""

    try:
        answer = generate(prompt)

        if "NOT_IN_SOURCES" in answer:
            return "The local database has insufficient information."

        selected = json.loads(answer)

        if not isinstance(selected, list):
            raise ValueError("Invalid AI response.")

        valid_movies = [
            movie for movie in matches
            if movie.movie_id in selected
        ]

        if not valid_movies:
            raise ValueError("No valid movie IDs returned.")

        lines = ["[AI GENERATED - Review before use]"]

        for movie in valid_movies[:3]:
            lines.append("\n" + movie.display())
            lines.append("Why it matches: " + movie.description)
            lines.append("Source ID: " + movie.movie_id)

        return "\n".join(lines)

    except (LLMUnavailable, ValueError) as error:
        return (
            f"AI unavailable or invalid response: {error}\n"
            + offline_answer(matches)
        )

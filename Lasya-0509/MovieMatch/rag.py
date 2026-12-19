import re

STOPWORDS = {
    "i", "me", "a", "an", "the", "to", "and",
    "with", "for", "of", "want", "watch",
    "movie", "movies", "film", "films",
    "recommend", "please", "some", "about",
    "would", "like", "show", "find", "good",
    "something", "can", "you", "is", "what"
}

SYNONYMS = {
    "funny": "comedy",
    "romantic": "romance",
    "scary": "horror",
    "animated": "animation",
    "sci-fi": "science fiction",
    "emotional": "drama"
}


def terms(text):
    text = text.lower()

    for word, replacement in SYNONYMS.items():
        text = re.sub(
            r"\b" + re.escape(word) + r"\b",
            replacement,
            text
        )

    return set(re.findall(r"\w+", text)) - STOPWORDS


def retrieve(question, movies, k=4):
    query = terms(question)

    genres = set()

    for movie in movies:
        genres.update(terms(movie.genre))

    requested_genres = query & genres
    scored = []

    for movie in movies:
        genre_words = terms(movie.genre)

        if requested_genres and not (
            requested_genres & genre_words
        ):
            continue

        movie_words = terms(
            movie.title + " " +
            movie.genre + " " +
            movie.description
        )

        score = len(query & movie_words)
        score += 2 * len(query & genre_words)

        if score > 0:
            scored.append((score, movie))

    scored.sort(key=lambda item: item[0], reverse=True)

    return [movie for score, movie in scored[:k]]


def build_context(movies):
    lines = []

    for movie in movies:
        lines.append(
            f"Source ID: {movie.movie_id}\n"
            f"Title: {movie.title}\n"
            f"Year: {movie.year}\n"
            f"Genre: {movie.genre}\n"
            f"Description: {movie.description}\n"
        )

    return "\n".join(lines)


def offline_answer(movies):
    lines = ["[OFFLINE MODE] Local movie recommendations:"]

    for movie in movies:
        lines.append(movie.display())
        lines.append(movie.description)

    return "\n".join(lines)
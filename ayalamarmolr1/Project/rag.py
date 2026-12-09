import json

# Common words that are ignored during retrieval.
STOPWORDS = ["the", "and", "for", "with", "what", "which",
             "how", "are", "from", "that", "this", "show",
             "list", "give", "find", "tell", "please",
             "about", "have", "make", "create", "playlist"]


# Extracts useful keywords from text.
def get_terms(value):
    text = str(value).lower()

    # Replaces punctuation with spaces.
    for character in ',.!?;:[]{}"-':
        text = text.replace(character, " ")

    words = text.split()
    useful_words = []

    # Removes short words, stopwords and duplicates.
    for word in words:
        if len(word) > 2 and word not in STOPWORDS:
            if word not in useful_words:
                useful_words.append(word)

    return useful_words


# Returns the relevance score used for sorting.
def score_key(pair):
    return pair[0]


# Retrieves up to four relevant songs based on the question.
def retrieve(question, records, limit=4):
    question_terms = get_terms(question)

    genres = ["pop", "rock", "indie", "electronic", "folk",
              "jazz", "classical", "country", "metal",
              "reggae", "hip-hop", "rap", "blues", "r&b"]

    requested_genres = []
    years = []

    # Identifies genres mentioned in the question.
    for genre in genres:
        if genre in question.lower().split() or genre in question_terms:
            requested_genres.append(genre)

    # Identifies specific years or decades.
    for word in question_terms:
        if len(word) == 4 and word.isdigit():
            if 1900 <= int(word) <= 2100:
                years.append(int(word))

        elif len(word) == 5 and word.endswith("s"):
            if word[:4].isdigit():
                start = int(word[:4])
                for year in range(start, start + 10):
                    years.append(year)

    scored_records = []

    # Filters out songs that do not match the genre or year.
    for record in records:
        if requested_genres and record["genre"].lower() not in requested_genres:
            continue

        if years and record["year"] not in years:
            continue

        record_terms = get_terms(json.dumps(record))
        score = 0

        # Adds one point for each matching keyword.
        for word in question_terms:
            if word in record_terms:
                score += 1

        # Stores the score and matching record as a tuple.
        if score > 0 or requested_genres or years:
            scored_records.append((score, record))

    # Sorts songs from highest to lowest relevance.
    scored_records.sort(key=score_key, reverse=True)

    results = []

    # Returns only the top matching records.
    for score, record in scored_records[:limit]:
        results.append(record)

    return results


# Provides an offline response when Ollama is unavailable.
def offline_answer(question, records):
    answer = "[Offline summary - Ollama is not available]\n"
    answer += "Question: " + question + "\n"
    answer += "Matching songs:\n"

    # Adds each matching song's ID, title and artist.
    for record in records:
        answer += record["item_id"] + ": "
        answer += record["title"] + " by "
        answer += record["artist"] + "\n"

    return answer
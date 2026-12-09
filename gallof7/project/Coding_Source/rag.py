# Common words that should not count as a match
STOPWORDS = {"the", "and", "for", "with", "what", "which", "how", "are", "from",
             "that", "this", "show", "list", "give", "find", "tell", "please",
             "about", "have", "song", "songs", "track", "tracks", "music",
             "playlist", "some", "can", "you", "make", "build", "suggest",
             "want", "need", "something", "any", "good", "best"}


# Turns text into a set of useful lowercase words, SONG = should work
def get_words(text):
    text = str(text).lower()
    for mark in ".,?!:;()[]'\"-&/":  #cases will still work!         # replace punctuation with spaces
        text = text.replace(mark, " ")
    words = set()
    for word in text.split():
        if len(word) > 2 and word not in STOPWORDS:
            words.add(word)
    return words


# Joins the VALUES of a track into one piece of text (not the field names)
def search_text(item):
    text = ""
    data = item.to_dict()
    for key in data:
        if key != "type":                     # "song" would match every song
            text = text + " " + str(data[key])
    return text


# Finds the k best matching tracks. Returns an empty list if nothing matches.
def retrieve(question, items, k=4):
    """Rank tracks by shared words with the question. O(n * k)."""
    question_words = get_words(question)
    scored = []                               # pairs of [score, track]
    for item in items:
        shared = question_words & get_words(search_text(item))   # words in both
        if len(shared) > 0:
            scored.append([len(shared), item])

    results = []
    while len(results) < k and len(scored) > 0:
        best = scored[0]                      # find the highest score left
        for pair in scored:
            if pair[0] > best[0]:
                best = pair
        results.append(best[1])
        scored.remove(best)
    return results


# Python adds up the length, so the AI never has to do math
def total_length(items):
    total = 0
    for item in items:
        total = total + item.duration
    seconds = total % 60
    text = str(total // 60) + ":"
    if seconds < 10:
        text = text + "0"
    return text + str(seconds)


# One line per track, with its ID, for the AI to read
def build_context(items):
    lines = []
    for item in items:
        lines.append("[Source " + item.track_id + "] " + item.display() +
                     " | tags: " + ", ".join(item.tags))
    return "\n".join(lines)


# The full instructions sent to the model
def build_prompt(question, items):
    prompt = "You are a music assistant for a Python class project.\n"
    prompt = prompt + "The sources below are tracks found in the user's own library. "
    prompt = prompt + "If a track appears in the sources, it IS in the library.\n"
    prompt = prompt + "Rules:\n"
    prompt = prompt + "1. Use ONLY the numbered sources below. Never invent songs, artists or numbers.\n"
    prompt = prompt + "2. If the sources do not contain the answer, reply exactly: NOT_IN_SOURCES\n"
    prompt = prompt + "3. Do not do any math. Use the numbers as given.\n"
    prompt = prompt + "4. Answer in one or two short sentences. Do not write a sources line.\n"
    prompt = prompt + "Example question: Do I have Song X by Artist Y?\n"
    prompt = prompt + "Example answer: Yes, Song X by Artist Y is in your library.\n"
    prompt = prompt + "Question: " + question + "\n"
    prompt = prompt + "Sources:\n" + build_context(items) + "\n"
    prompt = prompt + "Total length of these sources (calculated by Python): " + total_length(items) + "\n"
    return prompt

# Used when the AI is not available: just list what was found
def offline_answer(question, items):
    lines = ["[offline mode - AI model not available]",
             "Question: " + question,
             str(len(items)) + " matching track(s):"]
    for item in items:
        lines.append("  " + item.display())
    lines.append("Total length: " + total_length(items))
    return "\n".join(lines)


# TEST: runs only when you run this file directly. Delete it later.
if __name__ == "__main__":
    from library import MusicLibrary
    library = MusicLibrary()
    library.load()

    for question in ["upbeat workout songs", "chill romantic songs", "pizza recipe"]:
        print("Question:", question)
        found = retrieve(question, library.items)
        if len(found) == 0:
            print("  nothing found")
        for item in found:
            print("  " + item.display())

    print()
    print(offline_answer("upbeat workout songs", retrieve("upbeat workout songs", library.items)))
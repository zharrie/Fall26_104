import json
import rag
import llm_client

def find_target_seconds(question):
    """Read a request."""
    words = question.lower().replace("-"," ").split()
    for i in range(len(words) - 1):
        if words[i].isdigit():
            number = int(words[i])
            unit = words[i + 1].strip(".,?!")
            if unit in ["minute", "minutes", "min"]:
                return number * 60
            if unit in ["second", "seconds", "sec"]:
                    return number
            return None
#select song with reuested time limit
def choose_songs_for_time(records,target_seconds):
    
    chosen = []
    total_seconds = 0

    for record in records:
        song_duration = int(record["duration"])

        if total_seconds + song_duration <= target_seconds:
            chosen.append(record)
            total_seconds += song_duration
     return chosen,total_seconds
# Ai response
def ask(question, songs):


        records = []

        for song in songs:
            records.append({
                "item_id": song.item_id,
                "title": song.title,
                "artist": song.artist,
                "genre":song.genre,
                "year": song.year,
                "mood": song.mood,
                "duration": song.duration
            })
        matches = rag.retrieve(question, records, 4)

        if len(matches) == 0:
             return "No matching songs were found in the music library." []
        target_seconds = find_target_seconds(question)
        total_seconds = 0

        if target_seconds is not None:
             matches, total_seconds = choose_songs_for_time(matches, target_seconds)

             if len(matches) == 0:
                  return "No retrieved songs fit within that time limit." []
        source_text = ""

        for record in matches:
             source_text += "[Source" + record["item_id"] + "]"
             source_text += json.dumps(record) + "\n"

        prompt = (
             "you are a playlist assistant for a Python class Project." \n"
             "Use only song records supplied below. Do not invent songs,"
             "artist, genres, yars, or durations.\n"
             "If the records do not answer the question, reply exactly"
             "NOT_IN_SOURCES.\n"
             "Python has already selecte songs that fit the time limit."
             "Do not add or remove songs and do not calcute durations.\n"
             "Suggested a sensible order for the supplied songs.\n"
             "Question: " + question + "\n"
             "Python-computed playlist duration:" + str(total_seconds) +
             "seconds.\n"
             "Songs records:\n" + source_text
        )






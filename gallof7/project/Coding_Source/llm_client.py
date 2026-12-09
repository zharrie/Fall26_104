import json                                   # to build and read JSON text
from urllib import request                    # lets Python send a request (built in, nothing to install)

URL = "http://localhost:11434/api/generate"   # Ollama runs on your own computer at this address
MODEL = "qwen3:1.7b"                          # the model you already installed


# A custom error for "the model could not answer"
class LLMUnavailable(Exception):
    """Raised when the local model cannot give an answer."""


# Sends the prompt to the model and returns its answer as text
def generate(prompt):
    data = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,                      # get the whole answer at once
        "think": False,                       # skip the model's long thinking text
        "options": {"temperature": 0.2,       # low = stays close to the facts we give it
                    "num_predict": 400,       # maximum length of the answer
                    "num_ctx": 4096}          # how much text the model can read
    }
    body = json.dumps(data).encode("utf-8")   # turn the dictionary into bytes to send
    req = request.Request(URL, data=body, headers={"Content-Type": "application/json"})
    try:
        response = request.urlopen(req, timeout=120)    # wait up to 2 minutes
        result = json.loads(response.read().decode("utf-8"))
        response.close()
    except (OSError, ValueError):             # Ollama off, wrong model name, timeout, or bad reply
        raise LLMUnavailable("The local AI model is not available. Is Ollama running?")
    answer = result.get("response", "").strip()
    if answer == "":
        raise LLMUnavailable("The model gave an empty answer.")
    return answer


# TEST: runs only when you run this file directly. Delete it later.
if __name__ == "__main__":
    try:
        print(generate("In one short sentence, what is a playlist?"))
    except LLMUnavailable as error:
        print("[warning]", error)
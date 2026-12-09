import json
from urllib import request, error

#local Ollama server address and AI model being used.
HOST = "http://localhost:11434"
MODEL = "qwen3:1.7b"


#custom exception used when Ollama is unavailable.
class LLMUnavailable(Exception):
    pass


#sends a prompt to Ollama and returns the AI response.
def generate(prompt):

    #configures the model, prompt and response settings.
    data = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "think": False,
        "options": {
            "temperature": 0.2,
            "num_predict": 300
        }
    }

    #converts the dictionary into JSON and encodes it for transmission.
    request_data = json.dumps(data).encode("utf-8")

    # Creates an HTTP request to Ollama's API.
    web_request = request.Request(
        HOST + "/api/generate",
        data=request_data,
        headers={"Content-Type": "application/json"}
    )

    #sends the request and waits up to 120 seconds for a response.
    try:
        with request.urlopen(web_request, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))

    # Handles HTTP errors returned by Ollama.
    except error.HTTPError as problem:
        if problem.code != 400:
            raise LLMUnavailable("Ollama returned an error")

        #removes the think setting and retries if a 400 error occurs.
        data.pop("think")
        request_data = json.dumps(data).encode("utf-8")

        web_request = request.Request(
            HOST + "/api/generate",
            data=request_data,
            headers={"Content-Type": "application/json"}
        )

        try:
            with request.urlopen(web_request, timeout=120) as response:
                result = json.loads(response.read().decode("utf-8"))

        except (OSError, ValueError):
            raise LLMUnavailable("Ollama could not respond")

    #handles connection errors or invalid response data.
    except (OSError, ValueError):
        raise LLMUnavailable("Ollama is not running")

    #extracts the AI response and removes extra whitespace.
    answer = result.get("response", "").strip()

    #raises an exception if the AI returns an empty response.
    if answer == "":
        raise LLMUnavailable("Ollama returned an empty answer")

    return answer
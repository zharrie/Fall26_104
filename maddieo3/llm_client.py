from urllib import error, request
import json

HOST, MODEL, TIMEOUT = "http://localhost:11434", "qwen3:1.7b", 180

class LLMUnavailable(RuntimeError):
    """Raised when the local model cannot produce a usable answer."""
def is_available(timeout=3):
    try:
        with request.urlopen(f"{HOST}/api/tags", timeout=timeout) as response:
            return response.status == 200
    except OSError:
        return False

def _post(path, payload, timeout):
    req = request.Request(f"{HOST}/{path}", data=json.dumps(payload).encode("utf-8"), 
                          headers={"Content-Type": "application/json"})

    with request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def generate(prompt, model = MODEL, timeout = TIMEOUT):
    payload = {"model": model, "prompt": prompt, "stream": False,
               "think": False,
               "keep_alive": "10m",
               "options": {"temperature": 0.2, "num_ctx": 4096, "num_predict": 400}}
    try:
        try:
            body = _post("api/generate", payload, timeout)
        except error.HTTPError as exe:
            if exe.code != 400:
                raise
            payload.pop("think")
            body = _post("api/generate", payload, timeout)
    except (OSError, ValueError) as exe:
        raise LLMUnavailable(f"local model unavailable: {exe}") from exe
    text = str(body.get("response", "")).strip()
    if not text:
        raise LLMUnavailable("the model returned an empty response")
    return text
    
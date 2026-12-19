# MovieMatch - Local AI connection

import json
import urllib.request
import urllib.error

HOST = "http://localhost:11434"
MODEL = "qwen3:1.7b"


class LLMUnavailable(RuntimeError):
    pass


def generate(prompt):
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "think": False,
        "options": {
            "temperature": 0.2,
            "num_predict": 300
        }
    }

    try:
        req = urllib.request.Request(
            HOST + "/api/generate",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )

        with urllib.request.urlopen(req, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))

        answer = result.get("response", "").strip()

        if not answer:
            raise LLMUnavailable("AI returned an empty response.")

        return answer

    except (OSError, ValueError) as error:
        raise LLMUnavailable(str(error)) from error
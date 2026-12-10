"""Local Ollama HTTP transport using only the standard library."""
import json
from urllib import request, error
HOST = 'http://localhost:11434'
MODEL = 'qwen3:1.7b'
class LLMUnavailable(RuntimeError):
    """The local model did not return usable text."""

def _post(payload, timeout):
    req = request.Request(HOST + '/api/generate', data=json.dumps(payload).encode('utf-8'),
                          headers={'Content-Type': 'application/json'})
    with request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode('utf-8'))

def generate(prompt, model=MODEL, timeout=30):
    payload = dict(model=model, prompt=prompt, stream=False, think=False, keep_alive='10m',
                   options=dict(temperature=0, num_ctx=4096, num_predict=400))
    try:
        try:
            body = _post(payload, timeout)
        except error.HTTPError as exc:
            if exc.code != 400:
                raise
            payload.pop('think')
            body = _post(payload, timeout)
        if not isinstance(body, dict) or not isinstance(body.get('response'), str) or not body['response'].strip():
            raise ValueError('empty or malformed response')
        return body['response'].strip()
    except (OSError, ValueError, UnicodeError) as exc:
        raise LLMUnavailable(f'Local model unavailable ({type(exc).__name__}).') from exc

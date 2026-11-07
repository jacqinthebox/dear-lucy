# anon

Anonymize before anything reaches an LLM. Two tools share `anonymizer.py`
(Microsoft Presidio, reversible placeholders like `<PERSON_1>`).

- `anon_chat.py`: Gradio chat. Review each prompt, then approve.
- `anon_proxy.py`: OpenAI-compatible proxy for coding agents like OpenCode.
  Every request with text not sent before waits for approval at
  http://127.0.0.1:8000/approve. The page shows the exact text that will be
  sent, including anything the anonymizer missed.

## Setup

```bash
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
python -m spacy download en_core_web_lg
```

Optional, one term per line: `denylist.txt` (always replace, e.g. customer
names) and `allowlist.txt` (never replace).

## Proxy with OpenCode and Kimi

```bash
export UPSTREAM_BASE_URL=https://api.moonshot.ai/v1
export UPSTREAM_API_KEY=<moonshot key>
python anon_proxy.py
```

`opencode.json` (V1 config shape, tested with OpenCode 1.19.5):

```json
{
  "$schema": "https://opencode.ai/config.json",
  "provider": {
    "anon-kimi": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "Kimi via anonymizing proxy",
      "options": { "baseURL": "http://127.0.0.1:8000/v1", "apiKey": "dummy" },
      "models": { "<kimi model id>": { "name": "Kimi" } }
    }
  }
}
```

Then `opencode -m anon-kimi/<kimi model id>`.

## Tests

```bash
uv pip install -r requirements-dev.txt
python -m spacy download en_core_web_sm
pytest -q
```

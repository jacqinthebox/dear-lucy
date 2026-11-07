"""Anonymizing proxy for OpenAI-compatible chat completions.

OpenCode (or any OpenAI-compatible client) -> this proxy -> upstream LLM.

1. Anonymizes every string in the request messages.
2. Holds the request until you approve it at http://127.0.0.1:8000/approve.
   The page shows the exact anonymized text that will be sent, so you also
   see what the anonymizer missed. Text you approved before (the client
   resends the full history every call) passes silently.
3. Forwards the anonymized request upstream.
4. Puts the original values back in the reply before returning it.

Streaming: the upstream call is always non-streaming, so a placeholder can
never be split across chunks. If the client asked for a stream, the full
reply is sent back as a single server-sent-events stream.
"""

import asyncio
import html
import json
import logging
import os
import time
import uuid
from typing import Any

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response

from anonymizer import Anonymizer

UPSTREAM = os.getenv("UPSTREAM_BASE_URL", "https://api.moonshot.ai/v1").rstrip("/")
UPSTREAM_KEY = os.getenv("UPSTREAM_API_KEY", "")
APPROVAL_TIMEOUT = float(os.getenv("APPROVAL_TIMEOUT", "300"))

# Keys whose values are protocol fields, not content.
SKIP_KEYS = {"role", "type", "id", "tool_call_id", "name", "model"}

log = logging.getLogger("anon_proxy")
app = FastAPI()
anon = Anonymizer()
cache: dict[str, tuple[str, list[list[str]]]] = {}
pending: dict[str, dict[str, Any]] = {}
approved_texts: set[str] = set()
upstream = httpx.AsyncClient(timeout=600)


def anonymize_cached(text: str) -> tuple[str, list[list[str]]]:
    # The client resends the full history every call; analyze each text once.
    if text not in cache:
        cache[text] = anon.anonymize(text)
    return cache[text]


def walk(obj: Any, fn, rows: list | None = None, key: str | None = None) -> Any:
    """Apply fn to every content string in a JSON structure."""
    if isinstance(obj, dict):
        return {k: walk(v, fn, rows, k) for k, v in obj.items()}
    if isinstance(obj, list):
        return [walk(v, fn, rows, key) for v in obj]
    if isinstance(obj, str) and key not in SKIP_KEYS:
        new, found = fn(obj)
        if rows is not None:
            rows.extend(found)
        return new
    return obj


async def wait_for_approval(texts: list[str], rows: list[list[str]]) -> bool:
    """Hold the request until every text not sent before is approved."""
    new = [t for t in dict.fromkeys(texts) if t not in approved_texts]
    if not new:
        return True
    shown = {r[0]: r for r in rows if any(r[0] in t for t in new)}
    req_id = uuid.uuid4().hex[:8]
    event = asyncio.Event()
    pending[req_id] = {"texts": new, "rows": list(shown.values()), "event": event, "ok": False}
    log.warning("Request %s waits for approval at /approve", req_id)
    try:
        await asyncio.wait_for(event.wait(), APPROVAL_TIMEOUT)
    except TimeoutError:
        pass
    ok = pending.pop(req_id)["ok"]
    if ok:
        approved_texts.update(new)
    return ok


def to_sse(completion: dict) -> bytes:
    """Turn a full completion into an OpenAI-style stream."""
    base = {k: completion.get(k) for k in ("id", "created", "model")}
    base["object"] = "chat.completion.chunk"
    chunks = []
    for choice in completion.get("choices", []):
        msg = dict(choice.get("message", {}))
        for i, tc in enumerate(msg.get("tool_calls") or []):
            tc["index"] = i
        delta = {k: v for k, v in msg.items() if v is not None}
        chunks.append({**base, "choices": [{"index": choice.get("index", 0), "delta": delta}]})
        chunks.append(
            {
                **base,
                "choices": [
                    {
                        "index": choice.get("index", 0),
                        "delta": {},
                        "finish_reason": choice.get("finish_reason"),
                    }
                ],
            }
        )
    if completion.get("usage"):
        chunks.append({**base, "choices": [], "usage": completion["usage"]})
    body = "".join(f"data: {json.dumps(c)}\n\n" for c in chunks) + "data: [DONE]\n\n"
    return body.encode()


@app.post("/v1/chat/completions")
async def chat_completions(request: Request):
    body = await request.json()
    wants_stream = bool(body.pop("stream", False))
    body.pop("stream_options", None)

    rows: list[list[str]] = []
    texts: list[str] = []

    def anonymize_and_collect(text: str) -> tuple[str, list[list[str]]]:
        new, found = anonymize_cached(text)
        texts.append(new)
        return new, found

    body["messages"] = walk(body.get("messages", []), anonymize_and_collect, rows)

    if not await wait_for_approval(texts, rows):
        msg = "Request not approved in the anonymizing proxy."
        return JSONResponse({"error": {"message": msg}}, status_code=403)

    resp = await upstream.post(
        f"{UPSTREAM}/chat/completions",
        json=body,
        headers={"Authorization": f"Bearer {UPSTREAM_KEY}"},
    )
    if resp.status_code != 200:
        return Response(resp.content, resp.status_code, media_type="application/json")

    unknown: list[str] = []
    completion = walk(resp.json(), anon.deanonymize, unknown)
    if unknown:
        log.warning("Reply contains unknown placeholders: %s", sorted(set(unknown)))

    if wants_stream:
        return Response(to_sse(completion), media_type="text/event-stream")
    return JSONResponse(completion)


@app.get("/v1/models")
async def models():
    resp = await upstream.get(
        f"{UPSTREAM}/models", headers={"Authorization": f"Bearer {UPSTREAM_KEY}"}
    )
    return Response(resp.content, resp.status_code, media_type="application/json")


@app.get("/approve", response_class=HTMLResponse)
async def approve_page():
    parts = []
    for req_id, item in pending.items():
        texts = "".join(
            f"<pre style='white-space:pre-wrap'>{html.escape(t)}</pre><hr>"
            for t in item["texts"]
        )
        rows = "".join(
            "<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>"
            for r in item["rows"]
        )
        parts.append(
            f"<h3>Request {req_id}</h3>"
            f"<p>Text that will be sent:</p>{texts}"
            "<table border=1 cellpadding=4><tr><th>Placeholder</th><th>Type</th>"
            f"<th>Original</th></tr>{rows}</table>"
            f"<form method=post action=/approve/{req_id}/yes style=display:inline>"
            "<button>Approve and send</button></form> "
            f"<form method=post action=/approve/{req_id}/no style=display:inline>"
            "<button>Reject</button></form>"
        )
    content = "".join(parts) or "<p>Nothing waiting.</p>"
    # Refresh only while idle, so it does not reset scrolling through long text.
    refresh = "" if parts else "<meta http-equiv=refresh content=2>"
    return (
        f"<html><head>{refresh}<title>Approve</title></head>"
        f"<body style='font-family:sans-serif'><h2>Pending requests</h2>{content}"
        f"<p><small>{time.strftime('%H:%M:%S')}</small></p></body></html>"
    )


@app.post("/approve/{req_id}/{decision}")
async def decide(req_id: str, decision: str):
    item = pending.get(req_id)
    if item:
        item["ok"] = decision == "yes"
        item["event"].set()
    return RedirectResponse("/approve", status_code=303)


if __name__ == "__main__":
    import uvicorn

    # Localhost only: the approve page shows original values.
    uvicorn.run(app, host="127.0.0.1", port=int(os.getenv("PORT", "8000")))

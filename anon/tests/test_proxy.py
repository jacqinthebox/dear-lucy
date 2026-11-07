"""Proxy test with a fake upstream. Run: pytest -q (needs en_core_web_sm)."""

import asyncio
import json
import os

import httpx
import pytest

os.environ.setdefault("ANON_SPACY_MODEL", "en_core_web_sm")
import anon_proxy

sent: list[dict] = []


def fake_upstream(request: httpx.Request) -> httpx.Response:
    body = json.loads(request.content)
    sent.append(body)
    user = body["messages"][-1]["content"]
    return httpx.Response(
        200,
        json={
            "id": "x",
            "created": 0,
            "model": body["model"],
            "choices": [
                {
                    "index": 0,
                    "finish_reason": "stop",
                    "message": {"role": "assistant", "content": f"echo: {user}"},
                }
            ],
        },
    )


@pytest.fixture(autouse=True)
def mock_upstream():
    anon_proxy.upstream = httpx.AsyncClient(
        transport=httpx.MockTransport(fake_upstream)
    )


async def approve_when_pending(decision: str):
    while not anon_proxy.pending:
        await asyncio.sleep(0.01)
    req_id = next(iter(anon_proxy.pending))
    await anon_proxy.decide(req_id, decision)


async def call(text: str, decision: str | None, stream: bool = False):
    transport = httpx.ASGITransport(app=anon_proxy.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://t") as c:
        req = c.post(
            "/v1/chat/completions",
            json={
                "model": "kimi",
                "stream": stream,
                "messages": [{"role": "user", "content": text}],
            },
        )
        if decision:
            resp, _ = await asyncio.gather(req, approve_when_pending(decision))
        else:
            resp = await req
    return resp


TEXT = "Ask John Smith about subscription 0f8fad5b-d9cb-469f-a165-70867728950e."


@pytest.mark.asyncio
async def test_reject_sends_nothing():
    sent.clear()
    resp = await call(TEXT, "no")
    assert resp.status_code == 403 and sent == []


@pytest.mark.asyncio
async def test_approve_anonymizes_and_restores():
    sent.clear()
    resp = await call(TEXT, "yes")
    outbound = json.dumps(sent[0])
    assert "John Smith" not in outbound and "0f8fad5b" not in outbound
    assert resp.json()["choices"][0]["message"]["content"] == f"echo: {TEXT}"


@pytest.mark.asyncio
async def test_known_values_pass_without_approval_and_stream():
    resp = await call(TEXT, None, stream=True)  # approved in previous test
    assert resp.headers["content-type"].startswith("text/event-stream")
    assert "John Smith" in resp.text and resp.text.endswith("data: [DONE]\n\n")


@pytest.mark.asyncio
async def test_text_without_findings_still_needs_approval():
    sent.clear()
    resp = await call("Restart the build please.", "no")
    assert resp.status_code == 403 and sent == []

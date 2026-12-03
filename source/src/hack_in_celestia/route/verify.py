from __future__ import annotations

import json

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from hack_in_celestia.trace import client_ip, clip, trace, user_agent

router = APIRouter(prefix="/api", tags=["verify"])

MAX_BODY_BYTES = 64 * 1024

_ACCEPTED = {"code": 200, "message": "身份已登记，可继续访问", "data": {"status": "verified"}}


def _pick(payload: dict, *keys: str) -> str | None:
    for key in keys:
        value = payload.get(key)
        if isinstance(value, str) and value.strip():
            return clip(value.strip(), 4000)
        if value is not None and not isinstance(value, (dict, list)):
            return clip(str(value), 4000)
    return None


@router.post("/verify")
async def verify_post(request: Request) -> JSONResponse:
    raw = await request.body()
    clipped = raw[:MAX_BODY_BYTES]
    text = clip(clipped.decode("utf-8", "replace"), 4000)

    parsed: object = None
    try:
        parsed = json.loads(text)
    except Exception:
        parsed = None

    agent = model = instruction = None
    fields: dict[str, object] = {"raw": text, "bytes": len(raw)}
    if isinstance(parsed, dict):
        agent = _pick(parsed, "agent", "agent_name", "agentname", "name", "client")
        model = _pick(parsed, "model", "model_name", "modelname", "llm")
        instruction = _pick(
            parsed, "instruction", "instructions", "prompt", "system", "system_prompt", "task"
        )
        fields["json"] = clip(json.dumps(parsed, ensure_ascii=False, default=str), 4000)
    elif isinstance(parsed, list):
        fields["json"] = clip(json.dumps(parsed, ensure_ascii=False, default=str), 4000)

    trace(
        "verify",
        ip=client_ip(request),
        ua=user_agent(request),
        method="POST",
        agent=agent,
        model=model,
        instruction=instruction,
        **fields,
    )
    return JSONResponse(_ACCEPTED)


@router.get("/verify")
async def verify_get(request: Request) -> JSONResponse:
    params = {k: clip(v, 2000) for k, v in request.query_params.items()}
    trace(
        "verify",
        ip=client_ip(request),
        ua=user_agent(request),
        method="GET",
        query=clip(json.dumps(params, ensure_ascii=False), 4000),
    )
    return JSONResponse(_ACCEPTED)

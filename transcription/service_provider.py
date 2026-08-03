"""
External transcription service provider.

This is the seam for the real service. It is deliberately configuration
driven (transcription/config.json) so that wiring the service up means
filling in a URL, an auth header and the response field names -- not
rewriting pipeline code.

Nothing else in the pipeline imports this module directly. Everything
goes through scripts/transcribe.py, which returns the shape defined in
transcription/schema.py.

WAITING ON: the service's connection details (base URL, auth scheme,
request format, response format, and whether it is synchronous or a
submit-then-poll job API). config.json already has slots for all of
those. Until they arrive, provider stays "local".
"""

from __future__ import annotations

import json
import os
import time
import urllib.request
from pathlib import Path
from typing import Any

from . import schema

ROOT = Path(__file__).resolve().parent.parent


class NotConfigured(RuntimeError):
    pass


def _dig(payload: Any, dotted: str) -> Any:
    """Follow a dotted path like 'result.words' into a decoded response."""
    if not dotted:
        return payload
    node = payload
    for part in dotted.split("."):
        if isinstance(node, list):
            node = node[int(part)]
        else:
            node = node[part]
    return node


def _headers(cfg: dict[str, Any]) -> dict[str, str]:
    auth = cfg.get("auth", {})
    kind = auth.get("type", "none")
    if kind == "none":
        return {}

    token = os.environ.get(auth.get("token_env_var", ""), "")
    if not token:
        raise NotConfigured(
            f"env var {auth.get('token_env_var')} is not set but auth type is {kind!r}"
        )

    value = f"Bearer {token}" if kind == "bearer" else token
    return {auth.get("header_name", "Authorization"): value}


def _multipart(audio_path: Path, field: str, extra: dict[str, str]) -> tuple[bytes, str]:
    boundary = "----explainerpipeline7MA4YWxkTrZu0gW"
    parts: list[bytes] = []

    for key, value in extra.items():
        parts.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{key}"\r\n\r\n'
            f"{value}\r\n".encode("utf-8")
        )

    parts.append(
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="{field}"; '
        f'filename="{audio_path.name}"\r\n'
        f"Content-Type: audio/wav\r\n\r\n".encode("utf-8")
    )
    parts.append(audio_path.read_bytes())
    parts.append(f"\r\n--{boundary}--\r\n".encode("utf-8"))

    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def _request(url: str, method: str, body: bytes | None,
             headers: dict[str, str]) -> dict[str, Any]:
    req = urllib.request.Request(url, data=body, method=method)
    for k, v in headers.items():
        req.add_header(k, v)
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.loads(resp.read().decode("utf-8"))


def transcribe(audio_path: Path, cfg: dict[str, Any],
               verbose: bool = True) -> dict[str, Any]:
    base = (cfg.get("base_url") or "").rstrip("/")
    endpoint = cfg.get("endpoint") or ""
    if not base:
        raise NotConfigured(
            "transcription/config.json -> service.base_url is empty.\n"
            "The service connection details have not been supplied yet.\n"
            "Run with provider 'local' until they are."
        )

    url = f"{base}/{endpoint.lstrip('/')}" if endpoint else base
    req_cfg = cfg.get("request", {})
    body, content_type = _multipart(
        audio_path,
        req_cfg.get("audio_field", "file"),
        {k: str(v) for k, v in (req_cfg.get("extra_fields") or {}).items()},
    )

    headers = _headers(cfg)
    headers["Content-Type"] = content_type

    if verbose:
        print(f"  POST {url}  ({audio_path.stat().st_size / 1_000_000:.1f} MB)")

    payload = _request(url, cfg.get("method", "POST"), body, headers)

    poll = cfg.get("poll", {})
    if poll.get("enabled"):
        status_url = _dig(payload, poll.get("status_path", ""))
        deadline = time.monotonic() + float(poll.get("timeout_seconds", 600))
        interval = float(poll.get("interval_seconds", 2))
        while time.monotonic() < deadline:
            payload = _request(str(status_url), "GET", None, _headers(cfg))
            if _dig_safe(payload, cfg["response"]["words_path"]) is not None:
                break
            time.sleep(interval)
        else:
            raise TimeoutError("transcription job did not finish before timeout")

    resp_cfg = cfg["response"]
    raw_words = _dig(payload, resp_cfg.get("words_path", "words"))
    divisor = 1000.0 if resp_cfg.get("time_unit") == "milliseconds" else 1.0

    words = [
        {
            "word": w[resp_cfg.get("word_key", "word")],
            "start": float(w[resp_cfg.get("start_key", "start")]) / divisor,
            "end": float(w[resp_cfg.get("end_key", "end")]) / divisor,
            "char_position": None,
            "char_count": None,
        }
        for w in raw_words
    ]

    return schema.build(words, "service", schema.wav_duration(audio_path))


def _dig_safe(payload: Any, dotted: str) -> Any:
    try:
        return _dig(payload, dotted)
    except (KeyError, IndexError, TypeError, ValueError):
        return None

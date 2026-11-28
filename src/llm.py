"""Optional LLM access (Anthropic Messages API via stdlib urllib). No key -> returns None and the copilot
falls back to its deterministic, KG-only verbaliser. Set ANTHROPIC_API_KEY (and optionally LLM_MODEL)."""
import os, json, time, urllib.request, urllib.error

DEFAULT_MODEL = None  # Select an available model explicitly; never guess model IDs.


def available():
    return bool(os.environ.get("ANTHROPIC_API_KEY") and os.environ.get("LLM_MODEL"))


def ask(system, user, max_tokens=700, timeout=60):
    return ask_result(system, user, max_tokens, timeout).get("text")


def ask_result(system, user, max_tokens=2400, timeout=45):
    """Return explicit status/usage; failed calls are never scored as model answers."""
    key = os.environ.get("ANTHROPIC_API_KEY")
    model = os.environ.get("LLM_MODEL")
    if not key or not model:
        return {"status": "not_configured", "text": None, "model": model,
                "error": "Set ANTHROPIC_API_KEY and LLM_MODEL in the process environment."}
    body = json.dumps({"model": model, "max_tokens": max_tokens, "temperature": 0,
                       "system": system, "messages": [{"role": "user", "content": user}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, method="POST",
                                 headers={"content-type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01"})
    start = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = json.loads(r.read().decode())
        text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text").strip()
        return {"status": "success" if text else "empty_response", "text": text or None,
                "model": data.get("model", model), "usage": data.get("usage", {}),
                "stop_reason": data.get("stop_reason"), "elapsed_seconds": round(time.monotonic() - start, 3)}
    except urllib.error.HTTPError as error:
        detail = "HTTP %s" % error.code
    except (urllib.error.URLError, TimeoutError, ValueError, OSError, KeyError, TypeError) as error:
        detail = type(error).__name__
    return {"status": "api_error", "text": None, "model": model, "error": detail,
            "elapsed_seconds": round(time.monotonic() - start, 3)}

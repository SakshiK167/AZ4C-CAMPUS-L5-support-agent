
"""
A tiny client for any OpenAI-compatible chat endpoint, with tool calling.

Configuration:
    LLM_BASE_URL
    LLM_MODEL
    LLM_API_KEY
    LLM_EXTRA (optional JSON)
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request


def _post(url: str, body: dict, headers: dict, timeout: float) -> dict:
    """
    Send a chat request.

    Displays the actual API error response for easier debugging.
    Retries once without temperature/max_tokens if the model
    rejects those parameters.
    """

    for attempt in range(2):

        req = urllib.request.Request(
            url,
            json.dumps(body).encode("utf-8"),
            headers,
            method="POST"
        )

        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return json.load(response)

        except urllib.error.HTTPError as e:

            # CHANGE 1: Read error details for ALL HTTP errors,
            # including 401, 403, 404 and 429.
            detail = e.read().decode("utf-8", "replace")

            print(f"\nAPI ERROR: HTTP {e.code}")
            print("Error details:", detail)

            # CHANGE 2: Preserve the original retry behaviour.
            if (
                e.code == 400
                and attempt == 0
                and any(
                    parameter in detail
                    for parameter in ("temperature", "max_tokens")
                )
            ):
                body = {
                    k: v
                    for k, v in body.items()
                    if k not in ("temperature", "max_tokens")
                }
                continue

            raise

    raise AssertionError("Unreachable")


def chat(
    messages: list[dict],
    tools: list[dict] | None = None,
    temperature: float = 0.0,
    timeout: int = 120
) -> dict:

    base = os.environ.get(
        "LLM_BASE_URL",
        "http://localhost:11434/v1"
    ).rstrip("/")

    key = os.environ.get("LLM_API_KEY", "ollama")

    model = os.environ.get(
        "LLM_MODEL",
        "qwen2.5:7b"
    )

    body = {
        "model": model,
        "messages": messages,
        "temperature": temperature
    }

    if tools:
        body["tools"] = tools

    extra = json.loads(os.environ.get("LLM_EXTRA") or "{}")
    body.update(extra)

    headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {key}",
    "api-key": key,
    "User-Agent": "AZ4C-Campus-Agent/1.0"
}

    url = f"{base}/chat/completions"

    return _post(url, body, headers, timeout)["choices"][0]["message"]


if __name__ == "__main__":

    print("Testing LLM connection...")

    try:
        response = chat([
            {
                "role": "user",
                "content": "Say hello in five words."
            }
        ])

        print("\nLLM RESPONSE:")
        print(response.get("content"))

    except Exception as e:
        print("\nConnection failed:")
        print(type(e).__name__, str(e))

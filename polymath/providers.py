"""One way to ask any of the AIs a question and get JSON back. config/agents.yaml picks which."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass

import requests

# Grok and OpenAI take the same request, so one adapter serves both.
RESPONSES = {
    "grok": ("https://api.grok.com/v1", "XAI_API_KEY"),
    "openai": ("https://api.openai.com/v1", "OPENAI_API_KEY"),
}
CLAUDE_KEYS = ("CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY")
PROVIDERS = (*RESPONSES, "claude")


class ProviderError(RuntimeError):
    pass


@dataclass
class Answer:
    data: dict
    usage: str = ""


def ask(who: dict, system: str, user: str, schema: dict, limits: dict) -> Answer:
    if who["provider"] in RESPONSES:
        return _responses(who, system, user, schema)
    if who["provider"] == "claude":
        return _claude(who, system, user, schema, limits)
    raise ProviderError(f"config/agents.yaml names '{who['provider']}'; it can be one of: {', '.join(PROVIDERS)}")


def _responses(who: dict, system: str, user: str, schema: dict) -> Answer:
    base, key_name = RESPONSES[who["provider"]]
    key = os.environ.get(key_name)
    if not key:
        raise ProviderError(f"the secret {key_name} is missing")
    body = {
        "model": who["model"],
        "input": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "tools": [{"type": "web_search"}],
        "text": {"format": {"type": "json_schema", "name": schema["title"], "schema": schema}},
        "store": False,
    }
    if who["provider"] == "openai":
        body["text"]["format"]["strict"] = True
    if who.get("effort"):
        body["reasoning"] = {"effort": who["effort"]}
    for attempt in range(4):
        try:
            r = requests.post(f"{base}/responses", json=body, headers={"Authorization": f"Bearer {key}"}, timeout=(15, 1200))
        except requests.RequestException as e:
            if attempt == 3:
                raise ProviderError(f"no answer from {who['provider']} ({type(e).__name__})") from e
            time.sleep(PAUSE * 2**attempt)
            continue
        if r.status_code in (429, 500, 502, 503, 504, 529) and attempt < 3:
            time.sleep(PAUSE * 2**attempt)
            continue
        break
    if r.status_code != 200:
        raise ProviderError(f"{who['provider']} answered {r.status_code}: {r.text[:300]}")
    reply = r.json()
    if reply.get("status") not in (None, "completed"):
        raise ProviderError(f"{who['provider']} stopped early: {reply.get('status')} {reply.get('incomplete_details') or ''}")
    text = "".join(
        part.get("text", "")
        for item in reply.get("output", []) if item.get("type") == "message"
        for part in item.get("content", []) if part.get("type") == "output_text"
    )
    use = reply.get("usage") or {}
    return Answer(_json(text, who["provider"]), f"{use.get('input_tokens', '?')} tokens in, {use.get('output_tokens', '?')} out")


PAUSE = 5  # seconds before the first retry


def _claude(who: dict, system: str, user: str, schema: dict, limits: dict) -> Answer:
    exe = shutil.which("claude")
    if not exe:
        raise ProviderError("the claude command is not installed here")
    key = next((k for k in CLAUDE_KEYS if os.environ.get(k)), None)
    if not key:
        raise ProviderError(f"one of these secrets is needed: {' or '.join(CLAUDE_KEYS)}")
    # It may read the web and nothing else: no shell, no files, no plugins, and only its own key in view.
    cmd = [
        exe, "-p", "--output-format", "json", "--json-schema", json.dumps(schema), "--model", who["model"],
        "--system-prompt", system, "--safe-mode", "--strict-mcp-config", "--no-session-persistence",
        "--tools", "WebSearch,WebFetch", "--allowedTools", "WebSearch,WebFetch", "--permission-mode", "dontAsk",
        "--max-budget-usd", str(limits["max_usd_per_claude_run"]),
    ]
    if who.get("effort"):
        cmd += ["--effort", who["effort"]]
    with tempfile.TemporaryDirectory() as empty:
        env = {"PATH": os.environ["PATH"], "HOME": empty, "LANG": "C.UTF-8", key: os.environ[key]}
        try:
            done = subprocess.run(cmd, input=user, capture_output=True, text=True, encoding="utf-8", timeout=1800, cwd=empty, env=env)
        except subprocess.TimeoutExpired as e:
            raise ProviderError("claude took more than 30 minutes") from e
    try:
        reply = json.loads(done.stdout)
    except ValueError as e:
        raise ProviderError(f"claude ended with code {done.returncode}: {(done.stderr or done.stdout)[-300:]}") from e
    if reply.get("is_error"):
        raise ProviderError(f"claude stopped: {str(reply.get('result') or reply.get('subtype'))[:300]}")
    data = reply.get("structured_output")
    if not isinstance(data, dict):
        data = _json(str(reply.get("result", "")), "claude")
    return Answer(data, f"about ${reply.get('total_cost_usd', 0):.2f} at pay-per-use prices")


def _json(text: str, provider: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[-1].rsplit("```", 1)[0]
    try:
        data = json.loads(text)
    except ValueError as e:
        raise ProviderError(f"{provider} did not answer in the agreed form: {text[:200]!r}") from e
    if not isinstance(data, dict):
        raise ProviderError(f"{provider} did not answer in the agreed form")
    return data

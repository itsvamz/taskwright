"""Ollama-backed LLM client: fully local, open-weight models, no API key.

Talks to Ollama's native `/api/chat` endpoint (default http://localhost:11434).

* `chat()` returns the assistant text.
* `structured()` passes the pydantic model's JSON Schema as Ollama's `format` field, so the
  server constrains decoding to that schema (structured outputs, Ollama >= 0.5). The reply is
  then validated with pydantic; on a validation error the error is fed back once.

Every call is appended as one JSON line to the run's `llm_calls.jsonl` (model, options, token
counts from Ollama's `prompt_eval_count` / `eval_count`, duration), so the evidence report can
show usage even though there is no bill. Determinism: fixed `seed` and low temperature.
"""

from __future__ import annotations

import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import TypeVar

import httpx
from pydantic import BaseModel, ValidationError

from ..config import LLM

log = logging.getLogger("taskwright.llm")

T = TypeVar("T", bound=BaseModel)


class LLMError(RuntimeError):
    """Raised when the local LLM cannot produce a usable answer."""


class CallRecord(BaseModel):
    """One LLM call, recorded for the run manifest / evidence report."""

    model: str
    stage: str
    started_at: str
    duration_sec: float
    options: dict
    input_tokens: int | None = None
    output_tokens: int | None = None
    prompt_chars: int
    response_chars: int = 0
    done_reason: str | None = None
    error: str | None = None


class OllamaClient:
    def __init__(
        self,
        base_url: str | None = None,
        model: str | None = None,
        timeout: float | None = None,
        manifest: Path | None = None,
        stage: str = "unknown",
        num_ctx: int | None = None,
        seed: int | None = None,
    ):
        self.base_url = (base_url or LLM.base_url).rstrip("/")
        self.model = model or LLM.model
        self.num_ctx = num_ctx or LLM.num_ctx
        self.seed = LLM.seed if seed is None else seed
        self.manifest = manifest
        self.stage = stage
        self._client = httpx.Client(base_url=self.base_url, timeout=timeout or LLM.timeout)

    # ------------------------------------------------------------------ health

    def ping(self) -> None:
        """Fail fast with a clear message if Ollama is down or the model is not pulled."""
        try:
            tags = self._client.get("/api/tags", timeout=5).json()
        except Exception as exc:
            raise LLMError(f"Ollama is not reachable at {self.base_url} "
                           f"(start it with `ollama serve`): {exc}") from exc
        names = {m.get("name") for m in tags.get("models", [])}
        if self.model not in names and f"{self.model}:latest" not in names:
            raise LLMError(f"model {self.model!r} is not pulled; run `ollama pull {self.model}`")

    # ------------------------------------------------------------------ low level

    def _record(self, record: CallRecord) -> None:
        if self.manifest is None:
            return
        self.manifest.parent.mkdir(parents=True, exist_ok=True)
        with self.manifest.open("a") as fh:
            fh.write(record.model_dump_json() + "\n")

    def chat(
        self,
        messages: list[dict[str, str]],
        *,
        format: str | dict | None = None,
        temperature: float = 0.2,
        num_predict: int | None = 2048,
        stage: str | None = None,
        seed: int | None = None,
        num_ctx: int | None = None,
    ) -> str:
        """Send a chat request and return the assistant's message text."""
        options: dict = {
            "temperature": temperature,
            "num_ctx": num_ctx or self.num_ctx,
            "seed": self.seed if seed is None else seed,
        }
        if num_predict is not None:
            options["num_predict"] = num_predict
        payload: dict = {"model": self.model, "messages": messages, "stream": False,
                         "options": options}
        if format is not None:
            payload["format"] = format

        stage = stage or self.stage
        started_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        started = time.monotonic()
        prompt_chars = sum(len(m.get("content", "")) for m in messages)
        try:
            resp = self._client.post("/api/chat", json=payload)
            resp.raise_for_status()
            data = resp.json()
        except Exception as exc:
            msg = f"Ollama request failed: {exc}"
            self._record(CallRecord(model=self.model, stage=stage, started_at=started_at,
                                    duration_sec=round(time.monotonic() - started, 2),
                                    options=options, prompt_chars=prompt_chars, error=msg))
            raise LLMError(msg) from exc

        content = data.get("message", {}).get("content", "") or ""
        self._record(CallRecord(
            model=self.model, stage=stage, started_at=started_at,
            duration_sec=round(time.monotonic() - started, 2), options=options,
            input_tokens=data.get("prompt_eval_count"), output_tokens=data.get("eval_count"),
            prompt_chars=prompt_chars, response_chars=len(content),
            done_reason=data.get("done_reason"),
        ))
        if data.get("done_reason") == "length":
            log.warning("[%s] reply hit num_predict and was truncated", stage)
        return content

    # ----------------------------------------------------------------- structured

    def structured(
        self,
        system: str,
        user: str,
        schema: type[T],
        *,
        temperature: float = 0.1,
        num_predict: int | None = 2048,
        stage: str | None = None,
        seed: int | None = None,
        retries: int = 1,
        num_ctx: int | None = None,
    ) -> T:
        """Return one `schema` instance, using Ollama's schema-constrained decoding."""
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": user + "\n\nRespond with a single JSON object."},
        ]
        json_schema = schema.model_json_schema()
        last_error = ""
        for _ in range(retries + 1):
            content = self.chat(messages, format=json_schema, temperature=temperature,
                                num_predict=num_predict, stage=stage, seed=seed,
                                num_ctx=num_ctx)
            try:
                return schema.model_validate_json(content)
            except ValidationError as exc:
                last_error = str(exc)[:1500]
                messages += [
                    {"role": "assistant", "content": content},
                    {"role": "user", "content": "That JSON did not validate:\n" + last_error
                     + "\nReturn the corrected JSON object only."},
                ]
        raise LLMError(f"could not get valid {schema.__name__}: {last_error}")

    def close(self) -> None:
        self._client.close()


def read_manifest(path: Path) -> list[dict]:
    """Load a run's llm_calls.jsonl (tolerates a missing file)."""
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]

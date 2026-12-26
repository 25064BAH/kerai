import json
import os
import time
import requests
from core import fallback, model_router, prompt_manager
from monitoring import metrics
from prompts import TEACHER_SYSTEM_PROMPT


class LLMClient:
    def __init__(self) -> None:
        self.session = requests.Session()
        self.provider = os.getenv("LLM_PROVIDER", "ollama").lower()
        self.ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
        self.model = os.getenv("LLM_MODEL", "qwen2.5-coder:7b")
        self.api_base = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.api_key = os.getenv("OPENAI_API_KEY", "")

    def _options(self) -> dict:
        return {"temperature": 0.2, "num_ctx": int(os.getenv("OLLAMA_NUM_CTX", "8192"))}

    def warm_up(self) -> None:
        """Charge le modèle Ollama en mémoire avant la première question."""
        if self.provider in ("openai", "auto"):
            return
        try:
            self.session.post(
                f"{self.ollama_url}/api/generate",
                json={"model": self.model, "keep_alive": "30m", "options": self._options()},
                timeout=(5, 180),
            )
        except requests.RequestException:
            pass

    def stream_teacher(self, history: list[dict]):
        """Produit la réponse morceau par morceau."""
        if self.provider == "auto":
            yield from fallback.stream(self, history)
            return
        system = TEACHER_SYSTEM_PROMPT + prompt_manager.instructions(history)
        messages = [{"role": "system", "content": system}, *prompt_manager.localize(history)]
        openai = self.provider == "openai"
        model = self.model if openai else model_router.pick(history, self.model)
        body = {"model": model, "messages": messages, "stream": True}
        if openai:
            url = f"{self.api_base}/chat/completions"
            headers = {"Authorization": f"Bearer {self.api_key}"}
            body["temperature"] = 0.3
        else:
            url, headers = f"{self.ollama_url}/api/chat", {}
            body.update(think=False, keep_alive="30m", options=self._options())

        start, first = time.perf_counter(), None
        with self.session.post(url, headers=headers, json=body, stream=True, timeout=(5, 40 if openai else 180)) as resp:
            resp.raise_for_status()
            for line in resp.iter_lines(chunk_size=1):
                if openai and first is None and time.perf_counter() - start > 40:
                    raise RuntimeError("aucune réponse après 40 s")
                if openai:
                    if not line.startswith(b"data:"):
                        continue
                    line = line[5:].strip()
                    if line == b"[DONE]":
                        return
                if not line:
                    continue
                data = json.loads(line)
                if data.get("error"):
                    raise RuntimeError(data["error"])
                if openai:
                    choices = data.get("choices") or [{}]
                    piece = (choices[0].get("delta") or {}).get("content")
                else:
                    piece = (data.get("message") or {}).get("content")
                if piece:
                    if first is None:
                        first = time.perf_counter() - start
                    yield piece
                if not openai and data.get("done"):
                    metrics.record(model, first, time.perf_counter() - start, data)

    def ask_teacher(self, history: list[dict]) -> str:
        if self.provider == "auto":
            return "".join(fallback.stream(self, history))
        system = TEACHER_SYSTEM_PROMPT + prompt_manager.instructions(history)
        messages = [{"role": "system", "content": system}, *prompt_manager.localize(history)]

        if self.provider == "openai":
            resp = self.session.post(
                f"{self.api_base}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": 0.3,
                },
                timeout=120,
            )
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"]

        # Par défaut : Ollama local
        resp = self.session.post(
            f"{self.ollama_url}/api/chat",
            json={
                "model": model_router.pick(history, self.model),
                "messages": messages,
                "stream": False,
                "think": False,
                "options": self._options(),
                "keep_alive": "30m",
            },
            timeout=180,
        )
        resp.raise_for_status()
        return resp.json()["message"]["content"]
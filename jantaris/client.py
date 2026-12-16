import json
import os
import time
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional


class JantarisError(RuntimeError):
    def __init__(self, message: str, status: Optional[int] = None, body: Any = None):
        super().__init__(message)
        self.status = status
        self.body = body


class JantarisClient:
    """Zero-dependency Python client for the Jantaris API (https://jantaris.com/docs)."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://jantaris.com",
        timeout: int = 120,
    ):
        self.api_key = (api_key or os.environ.get("JANTARIS_API_KEY", "")).strip()
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _request(self, method: str, path: str, body: Optional[Dict[str, Any]] = None, auth: bool = True) -> Any:
        headers = {"Accept": "application/json", "User-Agent": "jantaris-sdk-python/0.1.0"}
        if auth:
            if not self.api_key:
                raise JantarisError("Missing API key. Pass api_key=... or set JANTARIS_API_KEY.")
            headers["Authorization"] = f"Bearer {self.api_key}"
        data = None
        if body is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(f"{self.base_url}{path}", data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8", "replace")
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", "replace")
            try:
                parsed = json.loads(raw)
            except Exception:
                parsed = raw
            raise JantarisError(f"HTTP {exc.code} on {method} {path}: {raw[:300]}", status=exc.code, body=parsed) from exc

    def models(self) -> Any:
        return self._request("GET", "/v1/models", auth=False)

    def status(self) -> Any:
        return self._request("GET", "/v1/status", auth=False)

    def chat(self, model: str, messages: List[Dict[str, Any]], **kwargs: Any) -> Any:
        payload = {"model": model, "messages": messages, **kwargs}
        return self._request("POST", "/v1/chat/completions", body=payload)

    def generate(self, model: str, input_params: Optional[Dict[str, Any]] = None, webhook_url: Optional[str] = None, **kwargs: Any) -> Any:
        inp = dict(input_params or {})
        inp.update(kwargs)
        payload: Dict[str, Any] = {"model": model, "input": inp}
        if webhook_url:
            payload["webhook_url"] = webhook_url
        return self._request("POST", "/v1/generate", body=payload)

    def task(self, task_id: str) -> Any:
        return self._request("GET", f"/v1/tasks/{task_id}")

    def generate_and_wait(
        self,
        model: str,
        poll_interval: float = 2.5,
        max_wait: int = 600,
        **input_params: Any,
    ) -> Any:
        created = self.generate(model=model, input_params=input_params)
        task_id = created.get("id") or created.get("task_id")
        if not task_id:
            return created
        deadline = time.time() + max_wait
        while time.time() < deadline:
            st = self.task(task_id)
            if st.get("status") == "succeeded":
                return st
            if st.get("status") in ("failed", "canceled", "cancelled"):
                raise JantarisError(f"Task {task_id} failed: {st.get('error')}", body=st)
            time.sleep(poll_interval)
        raise JantarisError(f"Task {task_id} timed out after {max_wait}s")

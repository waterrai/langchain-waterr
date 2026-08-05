"""Minimal HTTP client for the WaterrAI REST API (https://docs.waterr.ai)."""

from __future__ import annotations

import os
from typing import Any

import httpx

DEFAULT_BASE_URL = "https://api.waterr.ai/v1"


class WaterrAPIError(Exception):
    """Raised when the Waterr API returns a non-2xx response."""

    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = status_code
        self.message = message
        super().__init__(f"Waterr API error {status_code}: {message}")


class WaterrClient:
    """Thin sync/async wrapper around the WaterrAI REST API.

    Auth: API key from waterr.ai/settings?tab=api-keys, sent as
    ``Authorization: Bearer wai_<key>``. Read from the ``WATERR_API_KEY``
    environment variable when not passed explicitly.
    """

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 30.0,
    ) -> None:
        self.api_key = api_key or os.environ.get("WATERR_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Waterr API key not found. Pass api_key= or set the "
                "WATERR_API_KEY environment variable. Keys are minted at "
                "https://waterr.ai/settings?tab=api-keys"
            )
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    @property
    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def request(self, method: str, path: str, json: dict | None = None) -> Any:
        with httpx.Client(
            base_url=self.base_url, headers=self._headers, timeout=self.timeout
        ) as client:
            return self._process(client.request(method, path, json=json))

    async def arequest(self, method: str, path: str, json: dict | None = None) -> Any:
        async with httpx.AsyncClient(
            base_url=self.base_url, headers=self._headers, timeout=self.timeout
        ) as client:
            return self._process(await client.request(method, path, json=json))

    @staticmethod
    def _process(response: httpx.Response) -> Any:
        if response.status_code >= 400:
            try:
                message = response.json().get("message", response.text)
            except Exception:
                message = response.text
            raise WaterrAPIError(response.status_code, message)
        if response.status_code == 204 or not response.content:
            return {}
        return response.json()

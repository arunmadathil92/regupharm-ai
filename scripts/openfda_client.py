"""Small, paginated client for the openFDA drug-label endpoint."""

from __future__ import annotations

import os
from collections.abc import Iterator
from typing import Any

import requests
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


LABEL_ENDPOINT = "https://api.fda.gov/drug/label.json"
MAX_PAGE_SIZE = 1000
MAX_SKIP = 25_000


class OpenFDAError(RuntimeError):
    """Raised when openFDA returns an invalid response or request failure."""


class OpenFDAClient:
    """Fetch drug-label JSON pages with timeouts and transient retries."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        timeout: tuple[float, float] = (5.0, 30.0),
        retries: int = 3,
        session: requests.Session | None = None,
    ) -> None:
        load_dotenv()
        self.api_key = api_key or os.getenv("OPENFDA_API_KEY")
        self.timeout = timeout
        self.session = session or requests.Session()

        retry_policy = Retry(
            total=retries,
            connect=retries,
            read=retries,
            status=retries,
            backoff_factor=0.5,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=frozenset({"GET"}),
            respect_retry_after_header=True,
        )
        adapter = HTTPAdapter(max_retries=retry_policy)
        self.session.mount("https://", adapter)

    def fetch_page(
        self,
        *,
        search: str | None = None,
        limit: int = 100,
        skip: int = 0,
    ) -> dict[str, Any]:
        """Fetch and validate one page of drug-label records."""
        if not 1 <= limit <= MAX_PAGE_SIZE:
            raise ValueError(f"limit must be between 1 and {MAX_PAGE_SIZE}.")
        if not 0 <= skip <= MAX_SKIP:
            raise ValueError(f"skip must be between 0 and {MAX_SKIP}.")

        params: dict[str, str | int] = {"limit": limit, "skip": skip}
        if search:
            params["search"] = search
        if self.api_key:
            params["api_key"] = self.api_key

        try:
            response = self.session.get(
                LABEL_ENDPOINT,
                params=params,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            # Avoid echoing request URLs, which can contain an API key.
            raise OpenFDAError(
                f"openFDA request failed ({type(exc).__name__})."
            ) from None

        if not response.ok:
            message = f"HTTP {response.status_code} from openFDA"
            try:
                error_payload = response.json().get("error", {})
                detail = error_payload.get("message")
                if detail:
                    message += f": {detail}"
            except (ValueError, AttributeError):
                pass
            raise OpenFDAError(message)

        try:
            payload = response.json()
        except ValueError as exc:
            raise OpenFDAError("openFDA returned invalid JSON.") from exc

        if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
            raise OpenFDAError("openFDA response is missing its results array.")
        if not isinstance(payload.get("meta"), dict):
            raise OpenFDAError("openFDA response is missing its metadata object.")

        return payload

    def iter_pages(
        self,
        *,
        search: str | None = None,
        max_records: int = 200,
        page_size: int = 100,
    ) -> Iterator[dict[str, Any]]:
        """Yield API response pages up to a bounded record count.

        Offset pagination is capped at openFDA's documented skip limit.
        """
        if not 1 <= max_records <= MAX_SKIP:
            raise ValueError(f"max_records must be between 1 and {MAX_SKIP}.")
        if not 1 <= page_size <= MAX_PAGE_SIZE:
            raise ValueError(f"page_size must be between 1 and {MAX_PAGE_SIZE}.")

        skip = 0
        fetched = 0
        while fetched < max_records:
            limit = min(page_size, max_records - fetched)
            payload = self.fetch_page(search=search, limit=limit, skip=skip)
            records = payload["results"]
            if not records:
                break

            yield payload
            fetched += len(records)
            skip += len(records)

            if len(records) < limit:
                break

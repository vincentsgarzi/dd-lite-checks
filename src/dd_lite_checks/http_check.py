"""HTTP availability check: response time, status code, and optional content match."""

from __future__ import annotations

import re
import time

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .base import AgentCheck, Status

RETRY_METHODS = frozenset(["GET", "HEAD"])
RETRY_STATUSES = (502, 503, 504)


def build_session(retries: int, backoff_factor: float) -> requests.Session:
    retry = Retry(
        total=retries,
        backoff_factor=backoff_factor,
        status_forcelist=RETRY_STATUSES,
        method_whitelist=RETRY_METHODS,
        raise_on_status=False,
    )
    session = requests.Session()
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session


class HTTPCheck(AgentCheck):
    name = "http_check"

    def check(self) -> None:
        url = self.instance["url"]
        timeout = float(self.instance.get("timeout", 5))
        expected = int(self.instance.get("expected_status", 200))
        pattern = self.instance.get("content_match")
        session = build_session(
            int(self.instance.get("retries", 2)),
            float(self.instance.get("backoff_factor", 0.2)),
        )
        tags = [f"url:{url}"]
        start = time.monotonic()
        try:
            resp = session.get(url, timeout=timeout, verify=self.instance.get("tls_verify", True))
        except requests.exceptions.RequestException as exc:
            self.service_check("http.can_connect", Status.CRITICAL, f"{type(exc).__name__}: {exc}", tags)
            return
        finally:
            session.close()
        self.gauge("http.response_time", time.monotonic() - start, tags)
        self.service_check("http.can_connect", Status.OK, "", tags)

        if resp.status_code != expected:
            self.service_check(
                "http.status", Status.CRITICAL, f"expected {expected}, got {resp.status_code}", tags
            )
        elif pattern and not re.search(pattern, resp.text):
            self.service_check("http.status", Status.WARNING, f"content did not match {pattern!r}", tags)
        else:
            self.service_check("http.status", Status.OK, "", tags)

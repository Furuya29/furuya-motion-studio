"""Read-only Chrome CDP metadata probe for Google Flow.

Not wired to PCRA. This module never launches browsers, opens DevTools
WebSockets, sends DOM commands, reads cookies, signs in, uploads or spends
credits. The port MUST come from a separately authenticated PCRA owner
session, never an arbitrary prompt supplied by an agent or web page.
"""
from __future__ import annotations

from typing import Any, Callable
from urllib.request import (
    HTTPRedirectHandler, ProxyHandler, Request as HttpRequest, build_opener,
)

from chrome_migration import MAX_CDP_RESPONSE_BYTES, inspect_flow_tabs
from flow_contract import FlowContractError


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, hdrs, newurl):
        return None


def _local_get(url: str, *, timeout: float) -> bytes:
    """No proxies, no redirects; GET only to the explicitly validated loopback URL."""
    connection = build_opener(ProxyHandler({}), NoRedirects())
    with connection.open(HttpRequest(url, method="GET"), timeout=timeout) as reply:
        status = getattr(reply, "status", 200)
        if status != 200:
            raise FlowContractError("Local CDP endpoint did not return HTTP 200")
        return reply.read(MAX_CDP_RESPONSE_BYTES + 1)


def probe_chrome_flow_readonly(
    *,
    trusted_owner_port: int,
    expected_project_id: str | None = None,
    get: Callable[..., bytes] = _local_get,
) -> dict[str, Any]:
    """Observe the exact Google Flow tab on an owner-provided Chrome CDP port.

    A matching tab establishes neither identity nor login, model support,
    session authorization, availability of image editing, nor credit budget.
    """
    if type(trusted_owner_port) is not int or not 1024 <= trusted_owner_port <= 65535:
        raise FlowContractError("Unverified owner CDP port")
    url = f"http://127.0.0.1:{trusted_owner_port}/json/list"
    try:
        content = get(url, timeout=3)
        result = inspect_flow_tabs(content, owner_verified_port=trusted_owner_port,
                                   expected_project_id=expected_project_id)
    except (OSError, TimeoutError, ValueError, TypeError) as error:
        return {
            "status": "CHROME_CDP_READONLY_UNAVAILABLE",
            "reason_type": type(error).__name__,
            "flow_page_observed": False,
            "google_login_verified": False,
            "nano_banana_3_verified": False,
            "generation_authorized": False,
            "browser_mutated": False,
            "credits_spent": 0,
        }
    return {
        **result,
        "owner_port_source_attestation": "REQUIRED_BY_PCRA_NOT_PROVEN_HERE",
        "browser_mutated": False,
        "generation_authorized": False,
        "credits_spent": 0,
    }

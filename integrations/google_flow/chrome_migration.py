"""Chrome migration staging for the previously proven Opera GX / Flow CDP driver.

Pure functions only: no browser processes, filesystem changes, cookies,
credentials, HTTP requests, WebSocket connections or PCRA dispatch.
Existing v0.13 CDP code remains in the PCRA repository and is NOT duplicated.
"""
from __future__ import annotations

import json
import re
from pathlib import PureWindowsPath
from typing import Any
from urllib.parse import urlsplit

from flow_contract import FlowContractError

_UUID = re.compile(r"^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$", re.I)
_DEBUG_PATH = re.compile(r"^/devtools/page/[A-Za-z0-9_-]{5,200}$")
_DRIVE = re.compile(r"^[A-Za-z]:[\\/]")
MAX_CDP_RESPONSE_BYTES = 150_000
MAX_TABS = 100


def _win_path(value: str, label: str) -> PureWindowsPath:
    if (not isinstance(value, str) or len(value) > 1024 or
            not _DRIVE.match(value) or
            any(ch in value for ch in ("\x00", "\n", "\r", '"'))):
        raise FlowContractError(f"Invalid {label}")
    p = PureWindowsPath(value)
    if not p.is_absolute() or ".." in p.parts:
        raise FlowContractError(f"Unsafe {label}")
    return p


def _inside(candidate: PureWindowsPath, parent: PureWindowsPath) -> bool:
    child = str(candidate).casefold().rstrip("\\")
    root = str(parent).casefold().rstrip("\\")
    return child == root or child.startswith(root + "\\")


def plan_dedicated_chrome(
    *,
    chrome_executable: str,
    dedicated_profile: str,
    default_chrome_profile: str,
    legacy_opera_profile: str,
    flow_project_id: str | None = None,
) -> dict[str, Any]:
    """Prepare an inert operator-reviewed Chrome launch command.

    This does not validate installed path, owner consent, process ownership,
    account login, terms of use or automation readiness. Host-side admission
    must verify these before launching exactly one browser session.
    """
    chrome = _win_path(chrome_executable, "Chrome binary")
    profile = _win_path(dedicated_profile, "dedicated profile")
    regular = _win_path(default_chrome_profile, "regular Chrome profile")
    old_opera = _win_path(legacy_opera_profile, "legacy Opera profile")
    if chrome.name.casefold() != "chrome.exe":
        raise FlowContractError("Selected binary is not Chrome")
    if len(profile.parts) < 4:
        raise FlowContractError("Dedicated profile path is insufficiently scoped")
    if (_inside(profile, regular) or _inside(regular, profile) or
            _inside(profile, old_opera) or _inside(old_opera, profile)):
        raise FlowContractError("Profile isolation failed")
    if flow_project_id is not None and not _UUID.fullmatch(flow_project_id):
        raise FlowContractError("Invalid Flow project ID")
    url = ("https://flow.google.com/project/" + flow_project_id
           if flow_project_id else "https://flow.google.com/")
    return {
        "status": "CHROME_LAUNCH_PROPOSAL_ONLY",
        "launch_authorized": False,
        "profile_created": False,
        "browser_launched": False,
        "user_login_verified": False,
        "account_credits_spent": 0,
        "reuses_installed_chrome": True,
        "reuses_legacy_cdp_architecture": True,
        "profile_kind": "dedicated_persistent_no_cookie_copy",
        "argv_preview": [
            str(chrome),
            "--user-data-dir=" + str(profile),
            "--remote-debugging-address=127.0.0.1",
            "--remote-debugging-port=0",
            "--no-first-run",
            "--no-default-browser-check",
            url,
        ],
        "notes": [
            "Chrome >=136 requires non-default user-data-dir for remote debugging",
            "Do not close the user's ordinary Chrome; do not import Opera cookies",
            "Discover runtime port from owner-verified Chrome process/DevToolsActivePort",
            "CDP grants access to browser session; restrict port to loopback and PCRA owner scope",
            "Login is an owner-interactive action; never ask for passwords in chat",
        ],
    }


def inspect_flow_tabs(raw: bytes, *, owner_verified_port: int,
                      expected_project_id: str | None = None) -> dict[str, Any]:
    """Parse a bounded localhost /json/list snapshot obtained by trusted PCRA.

    A matched tab is NOT evidence of Google authentication, model availability
    or permission to run generation. Returns no WebSocket URL or page title.
    """
    if type(owner_verified_port) is not int or not 1024 <= owner_verified_port <= 65535:
        raise FlowContractError("Unverified CDP port")
    if expected_project_id is not None and not _UUID.fullmatch(expected_project_id):
        raise FlowContractError("Invalid Flow project ID")
    if not isinstance(raw, bytes) or len(raw) > MAX_CDP_RESPONSE_BYTES:
        raise FlowContractError("Invalid CDP snapshot size")
    try:
        tabs = json.loads(raw)
    except (UnicodeError, ValueError) as exc:
        raise FlowContractError("Invalid CDP snapshot") from exc
    if not isinstance(tabs, list) or len(tabs) > MAX_TABS:
        raise FlowContractError("Unbounded CDP target list")

    valid = []
    for tab in tabs:
        if not isinstance(tab, dict) or tab.get("type") != "page":
            continue
        url, socket = tab.get("url"), tab.get("webSocketDebuggerUrl")
        if not isinstance(url, str) or len(url) > 2048 or not isinstance(socket, str):
            continue
        try:
            page = urlsplit(url)
            cdp = urlsplit(socket)
            valid_page = (
                page.scheme == "https" and page.hostname == "flow.google.com"
                and page.port in (None, 443) and not page.username
                and not page.password and not page.fragment
                and (page.path == "/" or page.path.startswith("/project/"))
            )
            if not valid_page:
                continue
            if expected_project_id is not None:
                prefix = "/project/" + expected_project_id
                if page.path != prefix and not page.path.startswith(prefix + "/"):
                    continue
            valid_socket = (
                cdp.scheme == "ws" and cdp.hostname == "127.0.0.1"
                and cdp.port == owner_verified_port
                and _DEBUG_PATH.fullmatch(cdp.path) is not None
                and not cdp.query and not cdp.fragment
                and not cdp.username and not cdp.password
            )
            if not valid_socket:
                continue
            valid.append(tab)
        except (TypeError, ValueError):
            continue

    return {
        "status": "FLOW_TAB_MATCHED_READONLY" if len(valid) == 1
                  else ("FLOW_TAB_MISSING" if not valid else "FLOW_TAB_AMBIGUOUS"),
        "matching_tabs": len(valid),
        "flow_page_observed": len(valid) == 1,
        "google_login_verified": False,
        "nano_banana_3_verified": False,
        "editor_region_selection_verified": False,
        "generation_authorized": False,
        "browser_mutated": False,
        "credits_spent": 0,
    }

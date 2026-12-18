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
_TARGET_ID = re.compile(r"[A-Za-z0-9_-]{5,200}")
_DRIVE = re.compile(r"^[A-Za-z]:[\\/]")
MAX_CDP_RESPONSE_BYTES = 150_000
MAX_TABS = 100


def _win_path(value: str, label: str) -> PureWindowsPath:
    if (not isinstance(value, str) or len(value) > 1024 or
            not _DRIVE.match(value) or
            any(ch in value for ch in ("\x00", "\n", "\r", '"'))):
        raise FlowContractError(f"Invalid {label}")
    p = PureWindowsPath(value)
    if (not p.is_absolute() or ".." in p.parts or
            any(part.endswith((" ", ".")) or ":" in part for part in p.parts[1:])):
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


def _flow_path(url: str, project: str | None) -> str | None:
    # Reject ambiguous delimiters before urlsplit strips control characters.
    if (not isinstance(url, str) or len(url) > 2048 or not url.isascii()
            or any(ord(c) <= 32 or ord(c) == 127 or c in "#\\" for c in url)):
        return None
    try:
        page = urlsplit(url)
    except ValueError:
        return None
    if page.scheme != "https" or page.netloc not in ("flow.google.com", "flow.google.com:443"):
        return None
    if page.path == "/":
        return "/" if project is None else None
    parts = page.path.removesuffix("/").split("/")
    if (len(parts) < 3 or parts[:2] != ["", "project"] or not _UUID.fullmatch(parts[2])
            or (project is not None and parts[2] != project)
            or not all(re.fullmatch(r"[a-zA-Z0-9_-]+", item) for item in parts[3:])):
        return None
    return page.path


def _unique_keys(pairs):
    obj = dict(pairs)
    if len(pairs) != len(obj):
        raise FlowContractError("Ambiguous CDP metadata")
    return obj


def _flow_target(raw: bytes, port: int, project: str | None) -> tuple[int, str | None, str | None]:
    """Return count, internal socket and path. Never pass the latter two to a receipt."""
    if type(port) is not int or not 1024 <= port <= 65535:
        raise FlowContractError("Unverified CDP port")
    if project is not None and (not isinstance(project, str) or not _UUID.fullmatch(project)):
        raise FlowContractError("Invalid Flow project ID")
    if not isinstance(raw, bytes) or len(raw) > MAX_CDP_RESPONSE_BYTES:
        raise FlowContractError("Invalid CDP snapshot size")
    try:
        tabs = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_keys)
    except (ValueError, RecursionError):
        raise FlowContractError("Invalid CDP snapshot") from None
    if not isinstance(tabs, list) or len(tabs) > MAX_TABS:
        raise FlowContractError("Unbounded CDP target list")

    matches = []
    for tab in tabs:
        if not isinstance(tab, dict):
            raise FlowContractError("Invalid target entry")
        if tab.get("type") == "page":
            path = _flow_path(tab.get("url"), project)
            if path is not None:
                matches.append((tab, path))
    # Count before inspecting sockets. A second page with no socket is still ambiguous.
    if len(matches) != 1:
        return len(matches), None, None
    tab, path = matches[0]
    target = tab.get("id")
    if (not isinstance(target, str) or not _TARGET_ID.fullmatch(target)
            or sum(t.get("id") == target for t in tabs) != 1):
        return 0, None, None
    socket = f"ws://127.0.0.1:{port}/devtools/page/{target}"
    if tab.get("webSocketDebuggerUrl") != socket:
        return 0, None, None
    return 1, socket, path


def inspect_flow_tabs(raw: bytes, *, owner_verified_port: int,
                      expected_project_id: str | None = None) -> dict[str, Any]:
    """Summarize metadata without returning a socket, path, project ID or title."""
    count, _, _ = _flow_target(raw, owner_verified_port, expected_project_id)
    return {
        "status": "FLOW_TAB_MATCHED_READONLY" if count == 1
                  else ("FLOW_TAB_MISSING" if not count else "FLOW_TAB_AMBIGUOUS"),
        "matching_tabs": count,
        "flow_page_observed": count == 1,
        "google_login_verified": False,
        "nano_banana_3_verified": False,
        "editor_region_selection_verified": False,
        "generation_authorized": False,
        "browser_mutated": False,
        "credits_spent": 0,
    }

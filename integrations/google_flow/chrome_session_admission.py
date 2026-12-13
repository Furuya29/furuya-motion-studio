"""Pure admission preview for reuse of an existing owner-scoped Chrome session.

No filesystem or browser I/O. Evidence must come from a future authenticated
host collector; this module cannot authenticate observations or grant access.
Never feed an old Opera session key into the generic legacy start() method.
"""
from pathlib import PureWindowsPath
from typing import Mapping
from chrome_migration import _win_path
from flow_contract import FlowContractError

SESSION_KEY = "flow_chrome_owner"

def _same_path(left, right):
    return _win_path(left, "observed path") == _win_path(right, "expected path")

def assess_existing_session(*, expected_executable: str, expected_profile: str,
                            record: Mapping, host: Mapping) -> dict:
    """Classify candidate metadata; never expose CDP port or dispatch a command.

    Caller must collect current same-host observations independently of the
    runtime JSON, resolve actual paths/reparse aliases and verify trust/recency.
    """
    exe = _win_path(expected_executable, "expected executable")
    profile = _win_path(expected_profile, "expected profile")
    if exe.name.lower() != "chrome.exe" or len(profile.parts) < 4:
        raise FlowContractError("Invalid expected Chrome identity")
    result = {"status": "SESSION_NOT_QUALIFIED", "dispatch_enabled": False,
              "host_attestation_verified_here": False, "browser_launched": False,
              "login_verified": False, "credits_spent": 0}
    if not isinstance(record, Mapping) or not isinstance(host, Mapping):
        return result
    try:
        if (record.get("session_key") != SESSION_KEY or
                record.get("browser") != "chrome" or
                record.get("provider") != "social_browser_cdp" or
                record.get("state") != "running" or
                record.get("interactive") is not True or
                record.get("headless") is not False or
                not _same_path(record.get("executable"), expected_executable) or
                not _same_path(record.get("profile_path"), expected_profile)):
            return result
        pid, port = record.get("pid"), record.get("port")
        if (type(pid) is not int or pid <= 0 or type(port) is not int or
                not 1024 <= port <= 65535):
            return result
        if (type(host.get("process_pid")) is not int or host["process_pid"] != pid or
                type(host.get("listener_pid")) is not int or host["listener_pid"] != pid or
                type(host.get("listener_port")) is not int or host["listener_port"] != port or
                host.get("listener_address") != "127.0.0.1" or
                host.get("non_loopback_listener") is not False or
                host.get("process_creation_matches_record") is not True or
                host.get("owner_sid_matches") is not True or
                host.get("chrome_binary_trusted") is not True or
                host.get("profile_isolation_verified") is not True or
                host.get("resolved_paths_verified") is not True or
                not _same_path(host.get("process_executable"), expected_executable) or
                not _same_path(host.get("process_user_data_dir"), expected_profile)):
            return result
    except (FlowContractError, TypeError, ValueError):
        return result
    return {**result, "status": "CANDIDATE_MATCHES_SUPPLIED_OBSERVATIONS",
            "requires_authenticated_fresh_host_attestation": True,
            "requires_unique_flow_tab_probe": True}

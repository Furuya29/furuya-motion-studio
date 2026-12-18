"""Owner-side adapter for the installed, trusted PCRA BrowserCDPProvider.

Library only. No remote entry point, task, login, provider installation or
privilege change. The signed host supplies its root, preloaded engine and
lease check. Never infer permission from the presence of a profile or HOLD.
"""
from __future__ import annotations

import ctypes
import json
import os
from pathlib import Path, PureWindowsPath
import re
import stat
import subprocess
import sys
import threading
import time

from chrome_cdp_probe import _local_get
from chrome_flow_observer import observe_project
from chrome_migration import MAX_CDP_RESPONSE_BYTES, plan_dedicated_chrome
from chrome_session_admission import SESSION_KEY, assess_existing_session

_FIRST_RUN = threading.Lock()
_URL = "https://flow.google.com/"

# Fixed PowerShell. Input is a validated integer pair only. The process command
# stays in memory on this host and is never added to a public report or log.
_CHECK = r"""
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
$exe=Join-Path $env:ProgramFiles 'Google\Chrome\Application\chrome.exe'
$sig=Get-AuthenticodeSignature -LiteralPath $exe
if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch '(^|,\s*)CN="?Google LLC"?(,|$)'){throw 'signature'}
$sid=[Security.Principal.WindowsIdentity]::GetCurrent().User.Value
$session=(Get-Process -Id $PID).SessionId
$desk=@(Get-CimInstance Win32_Process -Filter "Name='explorer.exe' AND SessionId=$session")
if ($session -le 0 -or !$desk.Count -or (Invoke-CimMethod -InputObject $desk[0] -MethodName GetOwnerSid).Sid -ne $sid){throw 'desktop'}
if (@(Get-Process -Name UnrealBuildTool,UnrealEditor,UnrealEditor-Cmd,ShaderCompileWorker,cl,blender -ErrorAction SilentlyContinue).Count){throw 'busy'}
if ($procId -eq 0) {
  [pscustomobject]@{ready=$true} | ConvertTo-Json -Compress
  exit 0
}
$p=Get-CimInstance Win32_Process -Filter "Name='chrome.exe' AND ProcessId=$procId AND SessionId=$session"
if (!$p -or $p.ExecutablePath -ine $exe -or (Invoke-CimMethod -InputObject $p -MethodName GetOwnerSid).Sid -ne $sid){throw 'owner'}
$listeners=@(Get-NetTCPConnection -State Listen -LocalPort $port)
if ($listeners.Count -ne 1 -or $listeners[0].LocalAddress -ne '127.0.0.1' -or $listeners[0].OwningProcess -ne $procId){throw 'listener'}
$live=Get-Process -Id $procId
if($live.Path -ine $exe -or $live.SessionId -ne $session){throw 'process'}
[pscustomobject]@{pid=$p.ProcessId; exe=$p.ExecutablePath; cmd=$p.CommandLine;
  creation=$live.StartTime.ToUniversalTime().ToFileTimeUtc();
  port=$listeners[0].LocalPort; owner=$listeners[0].OwningProcess;
  address=$listeners[0].LocalAddress} | ConvertTo-Json -Compress
"""


def _require(ok):
    if not ok:
        raise PermissionError("Chrome owner session not qualified")


def _windows_state(pid=0, port=0):
    _require(os.name == "nt" and type(pid) is int and type(port) is int and
             ((pid == port == 0) or (0 < pid < 2**32 and 1024 <= port <= 65535)))
    shell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    command = f"$procId={pid}\n$port={port}\n" + _CHECK
    try:
        raw = subprocess.run([str(shell), "-NoLogo", "-NoProfile", "-NonInteractive",
                              "-Command", command], capture_output=True, timeout=12, check=True)
        result = json.loads(raw.stdout.decode("utf-8-sig"))
        _require(isinstance(result, dict))
        return result
    except (subprocess.SubprocessError, ValueError, OSError):
        raise PermissionError("Cannot confirm Windows process identity") from None


def _no_alias(path):
    _require(path.is_absolute() and path.drive.endswith(":") and ".." not in path.parts)
    for item in [*reversed(path.parents), path]:
        try:
            attrs = item.lstat().st_file_attributes
        except FileNotFoundError:
            continue
        _require(not (attrs & stat.FILE_ATTRIBUTE_REPARSE_POINT))
    _require(path.resolve() == path)


def _expected_arguments(exe, profile, port):
    # Reject unexpected switches even if the process also has the right ones.
    return [str(exe), "--remote-debugging-address=127.0.0.1", f"--remote-debugging-port={port}",
            f"--remote-allow-origins=http://127.0.0.1:{port}", "--user-data-dir=" + str(profile),
            "--no-first-run", "--no-default-browser-check", "--disable-session-crashed-bubble", _URL]


def _bind_process(record, observed, *, exe, profile, birth):
    pid, port = record.get("pid"), record.get("port")
    _require(type(pid) is int and pid > 0 and type(port) is int and 1024 <= port <= 65535)
    argv = _expected_arguments(exe, profile, port)
    _require(record.get("argv") == argv and
             observed.get("cmd") == subprocess.list2cmdline(argv) and
             observed.get("pid") == observed.get("owner") == pid and
             observed.get("port") == port and observed.get("address") == "127.0.0.1" and
             type(birth) is int and birth > 0 and observed.get("creation") == birth and
             PureWindowsPath(observed["exe"]) == PureWindowsPath(exe))
    return dict(process_pid=pid, listener_pid=pid, listener_port=port,
                listener_address="127.0.0.1", non_loopback_listener=False,
                process_creation_matches_record=True, creation_filetime=birth,
                interactive_owner=True, exclusive_listener=True, owner_sid_matches=True,
                chrome_binary_trusted=True, profile_isolation_verified=True,
                resolved_paths_verified=True, process_executable=observed["exe"],
                process_user_data_dir=str(profile))


def _paths(root):
    _require(os.name == "nt")
    root = Path(root)
    exe = Path(os.environ["ProgramFiles"]) / "Google/Chrome/Application/chrome.exe"
    state = root / "state/social_commerce"
    profile = state / "browser_profiles" / SESSION_KEY
    record = state / "browser_runtime" / (SESSION_KEY + ".json")
    hold = root / "state/maintenance/MAINTENANCE_HOLD.json"
    for path in (exe, profile, record, hold, root / "control/artifacts/social_browser"):
        _no_alias(path)
    _require(hold.is_file() and exe.is_file())
    plan_dedicated_chrome(
        chrome_executable=str(exe), dedicated_profile=str(profile),
        default_chrome_profile=str(Path(os.environ["LOCALAPPDATA"]) / "Google/Chrome/User Data"),
        legacy_opera_profile=str(Path(os.environ["APPDATA"]) / "Opera Software/Opera GX Stable"))
    return exe, profile, record


def check_first_run(root, engine):
    """Side-effect-free qualification. No browser construction or credential access."""
    exe, profile, record = _paths(root)
    _require(callable(engine.CDPSession.call) and callable(engine.BrowserCDPProvider.start))
    _require(_windows_state().get("ready") is True)
    return {"status": "RECONCILE_EXISTING" if profile.exists() or record.exists()
            else "FIRST_RUN_CANDIDATE", "launch_authorized": False, "browser_launched": False,
            "generation_authorized": False, "credits_spent": 0}


def _local_console():
    if os.name != "nt" or not sys.stdin.isatty() or not sys.stdout.isatty():
        return False
    from ctypes import wintypes as w
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.GetCurrentProcess.restype = w.HANDLE
    kernel.IsProcessInJob.argtypes = [w.HANDLE, w.HANDLE, ctypes.POINTER(w.BOOL)]
    member = w.BOOL()
    return bool(kernel.IsProcessInJob(kernel.GetCurrentProcess(), None, ctypes.byref(member))
                and not member.value and not ctypes.windll.shell32.IsUserAnAdmin())


def _provider(engine, control):
    # The installed provider uses _http_json for startup health checks. Apply
    # the same no-redirect, no-proxy and response bounds used by the observer.
    class LocalOnly(engine.BrowserCDPProvider):
        @staticmethod
        def _http_json(url, *, method="GET", timeout=4):
            match = re.fullmatch(r"http://127[.]0[.]0[.]1:([1-9][0-9]{3,4})/json/(version|list)", url)
            _require(method == "GET" and match and 1024 <= int(match[1]) <= 65535)
            raw = _local_get(url, timeout=timeout)
            _require(len(raw) <= MAX_CDP_RESPONSE_BYTES)
            return json.loads(raw)
    return LocalOnly(control)


def first_run(*, root, engine, check_lease):
    """Call only from the owner's approved interactive PCRA session.

    The private host holds the exclusive desktop/browser lease across launch.
    Its callback checks the actual grant, independently for each operation.
    Keep the returned observer local. No restoration from stale runtime JSON.
    """
    _require(_local_console() and check_lease("interactive_chrome") is True)
    _require(input("Digite ABRIR para iniciar o perfil dedicado do Flow. ") == "ABRIR")
    _require(_FIRST_RUN.acquire(blocking=False))
    try:
        _require(check_first_run(root, engine)["status"] == "FIRST_RUN_CANDIDATE")
        exe, profile, record = _paths(root)
        provider = _provider(engine, Path(root) / "control")
        _require(provider._choose_browser("chrome") == {"browser": "chrome", "executable": str(exe)})
        _require(check_lease("interactive_chrome") is True)
        _require(not record.exists() and not profile.exists())
        # Claim the new directory atomically across processes. Leave failures
        # for explicit reconciliation. Never retry a partially completed start.
        profile.mkdir(exist_ok=False)
        before = time.time_ns() // 100 + 116444736000000000
        output = provider.start(dict(session_key=SESSION_KEY, profile_name=SESSION_KEY,
                                     browser="chrome", interactive=True, headless=False, url=_URL))
        after = time.time_ns() // 100 + 116444736000000000
        _require(output.get("idempotent_replay") is False and output.get("healthy") is True)
        pid, port = output["pid"], output["port"]
        observed = _windows_state(pid, port)
        birth = observed["creation"]
        _require(before <= birth <= after)
        _require(_paths(root) == (exe, profile, record))
        _require(record.is_file() and record.stat().st_size <= 65536)
        original = record.read_bytes()
        runtime = json.loads(original)
        host = _bind_process(runtime, observed, exe=exe, profile=profile, birth=birth)
        admission = assess_existing_session(expected_executable=str(exe),
                                            expected_profile=str(profile), record=runtime, host=host)
        _require(admission["status"] == "CANDIDATE_MATCHES_SUPPLIED_OBSERVATIONS")
    finally:
        _FIRST_RUN.release()

    def read_authorized_session():
        _require(check_lease("observe_flow") is True and _paths(root) == (exe, profile, record))
        _require(record.stat().st_size == len(original) and record.read_bytes() == original)
        host = _bind_process(runtime, _windows_state(pid, port), exe=exe, profile=profile, birth=birth)
        _require(check_lease("observe_flow") is True)
        return runtime, host

    def inspect(project_id):
        return observe_project(expected_executable=str(exe), expected_profile=str(profile),
                               expected_project_id=project_id, read_authorized_session=read_authorized_session,
                               session_factory=engine.CDPSession)
    return inspect

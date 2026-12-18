"""Restricted, read-only Flow observation. No launcher, login or action dispatcher.

Internal Python API for a trusted host, never an MCP input schema. Only that
host can supply the legacy CDPSession and fresh, grant-checked observations.
"""
from __future__ import annotations

import json
from http.client import HTTPException
from pathlib import PureWindowsPath

from chrome_cdp_probe import _local_get
from chrome_migration import _flow_target, _UUID
from chrome_session_admission import SESSION_KEY, assess_existing_session

# Fixed expression. Never serialize text, filenames, input values, account data,
# active project IDs or a page-provided URL. A button label is only a hint.
_SIGNALS = frozenset({
    "image_model_label", "image_model_selected", "video_model_label",
    "video_model_selected", "edit_image_label", "region_label", "reference_label",
    "image_picker", "video_picker", "apply_label", "sign_in_label",
})

_JS = r"""(() => {
  if (self !== top || location.origin !== 'https://flow.google.com' ||
      location.pathname !== __PATH__ || location.username || location.password ||
      location.hash || document.readyState === 'loading') return null;
  const controls = document.querySelectorAll(
    'button,[role=button],[role=option],[role=tab],[role=radio],[role=menuitemradio],a[aria-label]');
  const pickers = document.querySelectorAll('input[type=file]:not(:disabled)');
  if (controls.length > 1500 || pickers.length > 40) return null;
  const labels = [];
  for (const el of controls) {
    if (el.closest('[inert],[hidden],[aria-hidden=true]') || !el.getClientRects().length ||
        !el.checkVisibility({checkOpacity:true, checkVisibilityCSS:true})) continue;
    const selected = ['aria-checked','aria-pressed','aria-selected']
      .some(a => el.getAttribute(a) === 'true');
    for (const s of [el.getAttribute('aria-label'), el.getAttribute('title'), el.innerText]) {
      if (s && s.length <= 96) labels.push([s.trim().replace(/\s+/g,' '), selected]);
    }
  }
  const has = (re, selected=false) => labels.some(([s,v]) => (!selected || v) && re.test(s));
  const image = /^(?:(?:model|modelo):\s*)?nano banana 3$/i;
  const video = /^(?:(?:model|modelo):\s*)?(?:gemini )?omni (?:flash 1[.,]2|1[.,]2 flash)$/i;
  const accepts = re => Array.from(pickers).some(p =>
    p.accept.toLowerCase().split(',').some(x => re.test(x.trim())));
  return {
    image_model_label:has(image), image_model_selected:has(image,true),
    video_model_label:has(video), video_model_selected:has(video,true),
    edit_image_label:has(/^(edit image|editar imagem)$/i),
    region_label:has(/^(select (area|region|object)|selecionar (área|região|objeto))$/i),
    reference_label:has(/^(add (a )?(reference|ingredient)|adicionar (referência|ingrediente))$/i),
    apply_label:has(/^(apply changes|aplicar alterações|aplicar mudanças)$/i),
    sign_in_label:has(/^(sign in|log in|entrar|fazer login)$/i),
    image_picker:accepts(/^(image\/(\*|png|jpeg|webp)|\.(png|jpe?g|webp))$/),
    video_picker:accepts(/^(video\/(\*|mp4|quicktime|x-msvideo|x-ms-wmv)|\.(mp4|mov|avi|wmv))$/)
  };
})()"""


def _report(status, **extras):
    return dict(status=status, dispatch_enabled=False, browser_mutated=False,
                google_login_verified=False, nano_banana_3_verified=False,
                editor_region_selection_verified=False, motion_transfer_verified=False,
                generation_authorized=False, credits_spent=0, **extras)


def _signals(reply):
    if not isinstance(reply, dict) or "exceptionDetails" in reply:
        return None
    obj = reply.get("result")
    if not isinstance(obj, dict) or obj.get("type") != "object":
        return None
    value = obj.get("value")
    if (not isinstance(value, dict) or value.keys() != _SIGNALS
            or not all(type(v) is bool for v in value.values())):
        return None
    for kind in ("image", "video"):
        if value[kind + "_model_selected"] and not value[kind + "_model_label"]:
            return None
    return dict(value)


def observe_project(*, expected_executable, expected_profile, expected_project_id,
                    read_authorized_session, session_factory, get=_local_get):
    """Re-check the same owner process before transport and before returning.

    The private callback must check the scoped lease, preserve HOLD, and
    independently collect a record + host observation each time. Creation time
    is a pinned process identity in Windows FILETIME ticks, not 'started_at'.
    Never call with untrusted callbacks or pass an MCP-provided host or port.
    """
    if (not isinstance(expected_project_id, str) or not _UUID.fullmatch(expected_project_id)
            or not isinstance(expected_profile, str)
            or PureWindowsPath(expected_profile).name.casefold() != SESSION_KEY):
        return _report("PROJECT_OR_PROFILE_REQUIRED")

    def identity():
        record, host = read_authorized_session()
        result = assess_existing_session(expected_executable=expected_executable,
                                         expected_profile=expected_profile,
                                         record=record, host=host)
        if result["status"] != "CANDIDATE_MATCHES_SUPPLIED_OBSERVATIONS":
            raise PermissionError
        birth = host.get("creation_filetime")
        if (type(birth) is not int or birth <= 0 or host.get("interactive_owner") is not True
                or host.get("exclusive_listener") is not True):
            raise PermissionError
        return record["pid"], birth, record["port"]

    try:
        pinned = identity()
        port = pinned[-1]
        endpoint = f"http://127.0.0.1:{port}/json/list"

        def target():
            return _flow_target(get(endpoint, timeout=3), port, expected_project_id)

        count, socket, path = target()
        if count != 1:
            return _report("FLOW_TAB_AMBIGUOUS" if count else "FLOW_TAB_MISSING")
        if identity() != pinned:
            raise PermissionError
        with session_factory(socket, timeout=4) as cdp:
            if identity() != pinned:
                raise PermissionError
            reply = cdp.call("Runtime.evaluate", {
                "expression": _JS.replace("__PATH__", json.dumps(path)),
                "returnByValue": True, "includeCommandLineAPI": False,
                "userGesture": False, "silent": True, "timeout": 1500,
            })
        signals = _signals(reply)
        if signals is None:
            return _report("DOM_NOT_CONFIRMED")
        if identity() != pinned or target() != (count, socket, path):
            return _report("SESSION_OR_TARGET_CHANGED")
        return _report("FLOW_CONTROLS_OBSERVED", signals=signals)
    except PermissionError:
        return _report("SESSION_NOT_QUALIFIED")
    except (OSError, ValueError, TypeError, RuntimeError, HTTPException, KeyError, EOFError):
        return _report("OBSERVATION_UNAVAILABLE")

import json
import shutil
import subprocess
import unittest
from unittest.mock import MagicMock

from chrome_flow_observer import _JS, _SIGNALS, observe_project
from chrome_migration import inspect_flow_tabs
from flow_contract import FlowContractError
from test_chrome_migration import PROJECT, PORT, tab, snapshot, options, plan_dedicated_chrome
from test_chrome_session_admission import EXE, HOST, RECORD, PROFILE


class ObserverTest(unittest.TestCase):
    def setUp(self):
        self.record = dict(RECORD, port=PORT)
        self.host = dict(HOST, listener_port=PORT, creation_filetime=12345,
                         interactive_owner=True, exclusive_listener=True)
        self.read = MagicMock(return_value=(self.record, self.host))
        self.get = MagicMock(return_value=snapshot(tab()))
        self.factory = MagicMock()
        self.call = self.factory.return_value.__enter__.return_value.call
        self.signals = dict.fromkeys(_SIGNALS, False)
        self.signals["image_model_label"] = True
        self.call.return_value = {"result": {"type": "object", "value": self.signals}}

    def observe(self, project=PROJECT, profile=PROFILE):
        return observe_project(expected_project_id=project, expected_profile=profile,
                               expected_executable=EXE, read_authorized_session=self.read,
                               session_factory=self.factory, get=self.get)

    def test_single_fixed_command_and_sanitized_result(self):
        out = self.observe()
        self.assertEqual(out["status"], "FLOW_CONTROLS_OBSERVED")
        self.assertTrue(out["signals"]["image_model_label"])
        self.assertFalse(out["signals"]["image_model_selected"])
        for k in ("dispatch_enabled", "browser_mutated", "generation_authorized",
                  "google_login_verified", "nano_banana_3_verified",
                  "editor_region_selection_verified", "motion_transfer_verified", "credits_spent"):
            self.assertFalse(out[k])
        for value in (PROJECT, "127.0.0.1", "ws://", "abcDEF123456", "chrome.exe", "profile_path"):
            self.assertNotIn(value, json.dumps(out))
        self.factory.assert_called_once_with(tab()["webSocketDebuggerUrl"], timeout=4)
        self.assertEqual(self.read.call_count, 4)
        self.assertEqual(self.get.call_count, 2)
        for args in self.get.call_args_list:
            self.assertEqual(args.args, (f"http://127.0.0.1:{PORT}/json/list",))
            self.assertEqual(args.kwargs, {"timeout": 3})
        self.call.assert_called_once()
        command, params = self.call.call_args.args
        self.assertEqual(command, "Runtime.evaluate")
        self.assertFalse(params["userGesture"])
        self.assertFalse(params["includeCommandLineAPI"])
        self.assertTrue(params["returnByValue"])
        self.assertIn('"/project/' + PROJECT + '"', params["expression"])
        for term in (".click(", ".value", "fetch(", "cookie", "Storage", "dispatchEvent"):
            self.assertNotIn(term, params["expression"])

    def test_no_io_without_id_and_dedicated_profile(self):
        for bad in (None, "", "unknown", 12, PROJECT + "/other"):
            self.assertEqual(self.observe(project=bad)["status"], "PROJECT_OR_PROFILE_REQUIRED")
        self.observe(profile=r"D:\Demo\Profile\Chrome")
        self.read.assert_not_called()
        self.get.assert_not_called()

    def test_no_io_without_verified_host(self):
        for key, value in (("creation_filetime", True), ("interactive_owner", False),
                           ("exclusive_listener", 1), ("owner_sid_matches", False)):
            self.read.return_value = (self.record, {**self.host, key: value})
            self.assertEqual(self.observe()["status"], "SESSION_NOT_QUALIFIED")
        self.get.assert_not_called()

    def test_pid_reuse_or_revocation(self):
        original = (self.record, self.host)
        self.read.side_effect = [original, (self.record, dict(self.host, creation_filetime=12346))]
        self.assertEqual(self.observe()["status"], "SESSION_NOT_QUALIFIED")
        self.factory.assert_not_called()
        self.read.side_effect = [original, original, PermissionError("private")]
        self.assertEqual(self.observe()["status"], "SESSION_NOT_QUALIFIED")
        self.call.assert_not_called()
        self.factory.return_value.__exit__.assert_called_once()

    def test_socket_must_match_unique_id_and_exact_loopback(self):
        base = tab()
        for row in [dict(base, id=invalid) for invalid in (None, "other", 1)] + [
            dict(base, webSocketDebuggerUrl=base["webSocketDebuggerUrl"].replace("//", "//@")),
            dict(base, webSocketDebuggerUrl=base["webSocketDebuggerUrl"] + "#"),
            dict(base, webSocketDebuggerUrl=base["webSocketDebuggerUrl"] + "\n"),
        ]:
            self.get.return_value = snapshot(row)
            self.assertEqual(self.observe()["status"], "FLOW_TAB_MISSING")
        self.get.return_value = snapshot(base, dict(base, url="https://example.org"))
        self.assertEqual(self.observe()["status"], "FLOW_TAB_MISSING")
        self.get.return_value = snapshot(base, dict(base, webSocketDebuggerUrl=None))
        self.assertEqual(self.observe()["status"], "FLOW_TAB_AMBIGUOUS")
        self.factory.assert_not_called()

    def test_disallow_ambiguous_url_or_page(self):
        url = tab()["url"]
        for v in (url.replace("//","//@"), url.replace("flow.","flow.\t"), url + "/../foo",
                  url + "/%2f", url + "//", url + "#", url + "/a\\b", url + "/..",
                  "https://flow.google.com/", "https://flow.google.com/project/fake"):
            self.get.return_value = snapshot(tab(url=v))
            self.assertEqual(self.observe()["status"], "FLOW_TAB_MISSING", v)
        self.factory.assert_not_called()

    def test_ambiguous_json_or_deep_recursion(self):
        for data in (b'[{"type":"page","type":"worker"}]', b"[" * 3000 + b"]" * 3000):
            with self.assertRaises(FlowContractError):
                inspect_flow_tabs(data, owner_verified_port=PORT)

    def test_reject_path_aliases(self):
        for suffix in (".", " ", ":data"):
            with self.assertRaises(FlowContractError):
                plan_dedicated_chrome(**options(dedicated_profile=PROFILE+suffix))

    def test_navigation_or_missing_target_discards_result(self):
        self.get.side_effect = [snapshot(tab()), snapshot(tab(url=tab()["url"] + "/edit"))]
        self.assertEqual(self.observe()["status"], "SESSION_OR_TARGET_CHANGED")
        self.call.return_value = {"result": {"type": "object", "value": None}}
        self.get.side_effect = None
        self.assertEqual(self.observe()["status"], "DOM_NOT_CONFIRMED")

    def test_error_shapes_do_not_leak_data(self):
        for reply in ({"exceptionDetails": "private"}, {}, None,
                      {"result": {"type": "object", "value": dict(self.signals, title="private")}},
                      {"result": {"type": "object", "value": dict(self.signals, apply_label=1)}},
                      {"result": {"type": "object", "value": dict(self.signals, video_model_selected=True)}}):
            self.call.return_value = reply
            out = self.observe()
            self.assertEqual(out["status"], "DOM_NOT_CONFIRMED")
            self.assertNotIn("private", json.dumps(out))

    def test_no_retry_on_failure(self):
        self.call.side_effect = RuntimeError("private")
        out = self.observe()
        self.assertEqual(out["status"], "OBSERVATION_UNAVAILABLE")
        self.assertNotIn("private", json.dumps(out))
        self.call.assert_called_once()

    @unittest.skipUnless(shutil.which("node"), "Node is needed for synthetic DOM fixtures")
    def test_execute_fixed_expression_in_synthetic_dom(self):
        expression = _JS.replace("__PATH__", '"/project/test"')
        js = r"""
const self={}, top=self, location={origin:"https://flow.google.com", pathname:"/project/test"};
function control(innerText, selected=false, hidden=false) {
  return {innerText, closest:()=>hidden, getClientRects:()=>[1], checkVisibility:()=>true,
          getAttribute:k=> k==='aria-checked' && selected ? 'true' : null}
}
const controls=[control('Nano Banana 3 Pro', true), control('Nano Banana 3'),
  control('Gemini Omni 1.2 Flash',true),control('Editar imagem'),control('Selecionar região'),
  control('Add ingredient'),control('Fazer login',false,true),control('Apply changes',false,true)];
const document={readyState:'complete', querySelectorAll:q=>q.startsWith('input')?
  [{accept:'image/*, .mp4'}]:controls};
const inspect=()=>""" + expression + """;
const valid=inspect(); location.pathname='/project/other'; const changed=inspect();
location.pathname='/project/test'; location.origin='https://example.org';
console.log(JSON.stringify([valid,changed,inspect()]));
"""
        valid, changed, wrong = json.loads(subprocess.check_output(
            ["node", "-e", js], text=True, timeout=5))
        self.assertIsNone(changed)
        self.assertIsNone(wrong)
        self.assertEqual(set(valid), _SIGNALS)
        self.assertEqual({k for k,v in valid.items() if v},
                         _SIGNALS - {"image_model_selected", "sign_in_label", "apply_label"})


if __name__ == "__main__":
    unittest.main()

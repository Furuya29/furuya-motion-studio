"""Chrome CDP migration regression tests; no browser launch or Google access."""
import json
import unittest

from chrome_migration import inspect_flow_tabs, plan_dedicated_chrome
from flow_contract import FlowContractError

PROJECT = "11111111-2222-3333-4444-555555555555"
PORT = 61354
PROFILE = r"E:\PCRemoteAgent\state\social_commerce\browser_profiles\flow_chrome_owner"
DEFAULT = r"C:\Users\Owner\AppData\Local\Google\Chrome\User Data"
OPERA = r"C:\Users\Owner\AppData\Roaming\Opera Software\Opera GX Stable"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def options(**kwargs):
    return {
        "chrome_executable": CHROME, "dedicated_profile": PROFILE,
        "default_chrome_profile": DEFAULT, "legacy_opera_profile": OPERA,
        **kwargs,
    }


def tab(url=None, ws=None):
    return {
        "type": "page", "id": "abcDEF123456",
        "url": url or "https://flow.google.com/project/" + PROJECT,
        "webSocketDebuggerUrl": ws or f"ws://127.0.0.1:{PORT}/devtools/page/abcDEF123456"
    }


def snapshot(*rows):
    return json.dumps(list(rows)).encode()


class ChromeMigrationTests(unittest.TestCase):
    def test_proposal_reuses_chrome_but_never_launches(self):
        r = plan_dedicated_chrome(**options(flow_project_id=PROJECT))
        self.assertFalse(r["launch_authorized"])
        self.assertFalse(r["browser_launched"])
        self.assertFalse(r["profile_created"])
        self.assertTrue(r["reuses_legacy_cdp_architecture"])
        self.assertIn("--remote-debugging-port=0", r["argv_preview"])
        self.assertIn("--remote-debugging-address=127.0.0.1", r["argv_preview"])
        self.assertIn("--user-data-dir=" + PROFILE, r["argv_preview"])
        self.assertNotIn("--no-sandbox", r["argv_preview"])
        self.assertNotIn("--remote-allow-origins=*", r["argv_preview"])

    def test_reject_ordinary_chrome_profile(self):
        for prof in (DEFAULT, DEFAULT + r"\Default", r"C:\Users\Owner\AppData\Local\Google\Chrome"):
            with self.subTest(prof=prof), self.assertRaises(FlowContractError):
                plan_dedicated_chrome(**options(dedicated_profile=prof))

    def test_reject_opera_profile_or_descendant(self):
        for prof in (OPERA, OPERA + r"\Cache"):
            with self.subTest(prof=prof), self.assertRaises(FlowContractError):
                plan_dedicated_chrome(**options(dedicated_profile=prof))

    def test_reject_non_chrome_binary(self):
        with self.assertRaises(FlowContractError):
            plan_dedicated_chrome(**options(chrome_executable=r"E:\Apps\User\Opera GX\opera.exe"))

    def test_reject_path_traversal_and_unc(self):
        for prof in (r"E:\PCRemoteAgent\..\ChromeProfile", r"\\server\share\Chrome"):
            with self.subTest(prof=prof), self.assertRaises(FlowContractError):
                plan_dedicated_chrome(**options(dedicated_profile=prof))

    def test_reject_wrong_project_id(self):
        with self.assertRaises(FlowContractError):
            plan_dedicated_chrome(**options(flow_project_id="../../evil"))

    def test_valid_flow_tab_still_not_auth_or_model(self):
        r = inspect_flow_tabs(snapshot(tab()), owner_verified_port=PORT, expected_project_id=PROJECT)
        self.assertEqual(r["status"], "FLOW_TAB_MATCHED_READONLY")
        self.assertTrue(r["flow_page_observed"])
        self.assertFalse(r["google_login_verified"])
        self.assertFalse(r["nano_banana_3_verified"])
        self.assertFalse(r["generation_authorized"])

    def test_reject_wrong_origin_even_subdomain_or_userinfo(self):
        for url in (
            "https://flow.google.com.evil.test/project/" + PROJECT,
            "http://flow.google.com/project/" + PROJECT,
            "https://evil.test@flow.google.com.evil.test/project/" + PROJECT,
            "https://flow.google.com:8443/project/" + PROJECT,
        ):
            with self.subTest(url=url):
                r = inspect_flow_tabs(snapshot(tab(url=url)), owner_verified_port=PORT, expected_project_id=PROJECT)
                self.assertEqual(r["status"], "FLOW_TAB_MISSING")

    def test_reject_wrong_project(self):
        r = inspect_flow_tabs(snapshot(tab(url="https://flow.google.com/project/00000000-0000-0000-0000-000000000001")),
                              owner_verified_port=PORT, expected_project_id=PROJECT)
        self.assertEqual(r["status"], "FLOW_TAB_MISSING")

    def test_reject_wrong_ws_destination(self):
        for ws in (
            "ws://evil.test:61354/devtools/page/abcDEF123456",
            "ws://127.0.0.1:55870/devtools/page/abcDEF123456",
            "ws://127.0.0.1:61354/devtools/browser/abcDEF123456",
            "ws://127.0.0.1:61354/devtools/page/abcDEF123456?x=y",
            "wss://127.0.0.1:61354/devtools/page/abcDEF123456"
        ):
            with self.subTest(ws=ws):
                r = inspect_flow_tabs(snapshot(tab(ws=ws)), owner_verified_port=PORT)
                self.assertEqual(r["status"], "FLOW_TAB_MISSING")

    def test_duplicate_tabs_fail_closed(self):
        r = inspect_flow_tabs(snapshot(tab(), tab()), owner_verified_port=PORT)
        self.assertEqual(r["status"], "FLOW_TAB_AMBIGUOUS")
        self.assertFalse(r["generation_authorized"])

    def test_empty_tabs_fail_closed(self):
        r = inspect_flow_tabs(snapshot(), owner_verified_port=PORT)
        self.assertEqual(r["status"], "FLOW_TAB_MISSING")

    def test_invalid_port_must_be_owner_verified(self):
        for bad in (0, 80, 65536, True, "61354", None):
            with self.subTest(port=bad), self.assertRaises(FlowContractError):
                inspect_flow_tabs(snapshot(tab()), owner_verified_port=bad)

    def test_reject_unbounded_response(self):
        with self.assertRaises(FlowContractError):
            inspect_flow_tabs(b"x" * 150001, owner_verified_port=PORT)
        with self.assertRaises(FlowContractError):
            inspect_flow_tabs(snapshot(*([tab()] * 101)), owner_verified_port=PORT)

    def test_reject_invalid_json(self):
        with self.assertRaises(FlowContractError):
            inspect_flow_tabs(b"{bad", owner_verified_port=PORT)

    def test_no_browser_io_or_side_effect_imports(self):
        import ast
        import inspect
        import chrome_migration
        source = inspect.getsource(chrome_migration)
        tree = ast.parse(source)
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imports.append(node.module or "")
        for prefix in ("subprocess", "socket", "urllib.request", "requests",
                       "playwright", "selenium", "winreg"):
            self.assertFalse(any(name == prefix or name.startswith(prefix + ".")
                                 for name in imports), prefix)
        self.assertNotIn("subprocess.Popen", source)
        self.assertNotIn("urlopen(", source)
        self.assertNotIn(".click(", source)


if __name__ == "__main__":
    unittest.main()

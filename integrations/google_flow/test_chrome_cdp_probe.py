"""Offline Chrome local CDP probe tests; never access real loopback."""
import json
import unittest

from chrome_cdp_probe import probe_chrome_flow_readonly
from flow_contract import FlowContractError

ID = "11111111-2222-3333-4444-555555555555"
PORT = 61354
TAB = {"type": "page", "id": "abcdef1234", "url": "https://flow.google.com/project/" + ID,
       "webSocketDebuggerUrl": f"ws://127.0.0.1:{PORT}/devtools/page/abcdef1234"}


class ChromeCdpProbeTests(unittest.TestCase):
    def test_exact_local_url_only(self):
        urls = []

        def getter(url, timeout):
            urls.append((url, timeout))
            return json.dumps([TAB]).encode()

        result = probe_chrome_flow_readonly(
            trusted_owner_port=PORT, expected_project_id=ID, get=getter)
        self.assertEqual(urls, [("http://127.0.0.1:61354/json/list", 3)])
        self.assertTrue(result["flow_page_observed"])
        self.assertFalse(result["google_login_verified"])
        self.assertFalse(result["nano_banana_3_verified"])
        self.assertFalse(result["generation_authorized"])

    def test_invalid_port_no_io(self):
        calls = []

        def getter(*args, **kwargs):
            calls.append("called")
            return b"[]"

        for port in (True, None, 0, 80, "61354", 65536):
            with self.subTest(port=port), self.assertRaises(FlowContractError):
                probe_chrome_flow_readonly(trusted_owner_port=port, get=getter)
        self.assertEqual(calls, [])

    def test_offline_session_does_not_start_browser(self):
        def getter(url, timeout):
            raise ConnectionRefusedError("No listener")

        result = probe_chrome_flow_readonly(trusted_owner_port=PORT, get=getter)
        self.assertEqual(result["status"], "CHROME_CDP_READONLY_UNAVAILABLE")
        self.assertFalse(result["flow_page_observed"])
        self.assertFalse(result["generation_authorized"])
        self.assertFalse(result["browser_mutated"])

    def test_wrong_browser_target_does_not_claim_flow(self):
        def getter(url, timeout):
            return json.dumps([{"type": "page",
                                "url": "https://example.org/",
                                "webSocketDebuggerUrl": TAB["webSocketDebuggerUrl"]}]).encode()

        result = probe_chrome_flow_readonly(trusted_owner_port=PORT, get=getter)
        self.assertFalse(result["flow_page_observed"])
        self.assertFalse(result["generation_authorized"])

    def test_unbounded_payload_fails_closed(self):
        result = probe_chrome_flow_readonly(
            trusted_owner_port=PORT,
            get=lambda *_args, **_kwargs: b"x" * 150001)
        self.assertEqual(result["status"], "CHROME_CDP_READONLY_UNAVAILABLE")
        self.assertFalse(result["google_login_verified"])

    def test_malformed_json_fails_closed(self):
        result = probe_chrome_flow_readonly(
            trusted_owner_port=PORT,
            get=lambda *_args, **_kwargs: b"{untrusted")
        self.assertEqual(result["status"], "CHROME_CDP_READONLY_UNAVAILABLE")

    def test_https_redirect_does_not_follow(self):
        import inspect
        import chrome_cdp_probe
        source = inspect.getsource(chrome_cdp_probe)
        self.assertIn("NoRedirects", source)
        self.assertIn("ProxyHandler({})", source)
        self.assertNotIn("subprocess.", source)
        self.assertNotIn("CDPSession(", source)


if __name__ == "__main__":
    unittest.main()

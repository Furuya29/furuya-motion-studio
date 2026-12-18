"""Fixtures only. Never invoke a Windows process or an installed browser."""
from pathlib import Path
import json
import subprocess
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import chrome_owner_windows as w
from test_chrome_session_admission import EXE, PROFILE, RECORD
from test_chrome_migration import PROJECT


class OwnerWindowsTests(unittest.TestCase):
    def setUp(self):
        self.port = RECORD["port"]
        self.argv = w._expected_arguments(EXE, PROFILE, self.port)
        self.record = dict(RECORD, argv=self.argv)
        self.observed = dict(pid=RECORD["pid"], owner=RECORD["pid"], port=self.port,
                             address="127.0.0.1", creation=1000, exe=EXE,
                             cmd=subprocess.list2cmdline(self.argv))

    def bind(self, **overrides):
        return w._bind_process(self.record, {**self.observed, **overrides},
                               exe=EXE, profile=PROFILE, birth=1000)

    def test_owner_pin_and_origin(self):
        self.assertEqual(self.bind()["creation_filetime"], 1000)
        self.assertIn("--remote-allow-origins=http://127.0.0.1:" + str(self.port), self.argv)
        self.assertIn("--user-data-dir=" + PROFILE, self.argv)
        self.assertNotIn("--remote-debugging-port=0", self.argv)

    def test_reject_stale_or_modified_process(self):
        for changes in (dict(creation=999), dict(pid=124), dict(owner=124),
                        dict(port=self.port + 1), dict(address="::1"),
                        dict(cmd=self.observed["cmd"] + " --user-data-dir=another"),
                        dict(cmd=self.observed["cmd"].replace("127.0.0.1", "0.0.0.0")),
                        dict(exe=r"C:\Example\chrome.exe")):
            with self.subTest(changes=changes), self.assertRaises(PermissionError):
                self.bind(**changes)

    def test_no_network_until_exact_local_metadata_get(self):
        class Provider:
            def __init__(self, root):
                self.root = root
        provider = w._provider(SimpleNamespace(BrowserCDPProvider=Provider), Path("demo"))
        url = f"http://127.0.0.1:{self.port}/json/version"
        with patch.object(w, "_local_get", return_value=b"{}") as get:
            for invalid in (url + "#", url + "?foo", url.replace("version", "new"),
                            url.replace("127.0.0.1", "localhost"), url.replace(str(self.port), "99999")):
                with self.assertRaises(PermissionError):
                    provider._http_json(invalid)
            with self.assertRaises(PermissionError):
                provider._http_json(url, method="POST")
            get.assert_not_called()
            self.assertEqual(provider._http_json(url), {})
            get.assert_called_once_with(url, timeout=4)

    def test_no_automatic_launch(self):
        engine = MagicMock()
        for console, consent in ((False, True), (True, False), (True, 1)):
            with patch.object(w, "_local_console", return_value=console), self.assertRaises(PermissionError):
                w.first_run(root="demo", engine=engine, check_lease=lambda _: consent)
        engine.BrowserCDPProvider.assert_not_called()

    def test_existing_profile_or_record_is_not_replaced(self):
        for has_profile, has_record in ((True, False), (False, True), (True, True)):
            profile, record = MagicMock(), MagicMock()
            profile.exists.return_value = has_profile
            record.exists.return_value = has_record
            with (patch.object(w, "_local_console", return_value=True),
                  patch("builtins.input", return_value="ABRIR"),
                  patch.object(w, "_windows_state", return_value={"ready": True}),
                  patch.object(w, "_paths", return_value=(EXE, profile, record)),
                  patch.object(w, "_provider") as provider):
                with self.assertRaises(PermissionError):
                    w.first_run(root="demo", engine=MagicMock(), check_lease=lambda _: True)
                provider.assert_not_called()
                profile.mkdir.assert_not_called()

    def test_exclusive_launch_and_lease_revocation_after_login(self):
        profile, record, provider = MagicMock(), MagicMock(), MagicMock()
        profile.__str__.return_value = PROFILE
        profile.exists.return_value = False
        record.exists.return_value = False
        body = json.dumps(self.record).encode()
        record.read_bytes.return_value = body
        record.stat.return_value.st_size = len(body)
        provider._choose_browser.return_value = dict(browser="chrome", executable=EXE)
        provider.start.return_value = dict(pid=RECORD["pid"], port=self.port,
                                           healthy=True, idempotent_replay=False)
        engine = MagicMock()
        with (patch.object(w, "_local_console", return_value=True),
              patch("builtins.input", return_value="ABRIR"),
              patch.object(w, "_windows_state", side_effect=[{"ready": True}, self.observed]),
              patch.object(w, "_paths", return_value=(EXE, profile, record)),
              patch.object(w, "_provider", return_value=provider),
              patch.object(w.time, "time_ns", return_value=(1000-116444736000000000)*100)):
            inspect = w.first_run(root="demo", engine=engine, check_lease=lambda k: k=="interactive_chrome")
            profile.mkdir.assert_called_once_with(exist_ok=False)
            provider.start.assert_called_once_with(dict(
                session_key=w.SESSION_KEY, profile_name=w.SESSION_KEY, browser="chrome",
                interactive=True, headless=False, url="https://flow.google.com/"))
            self.assertEqual(inspect(PROJECT)["status"], "SESSION_NOT_QUALIFIED")
            engine.CDPSession.assert_not_called()


if __name__ == "__main__":
    unittest.main()

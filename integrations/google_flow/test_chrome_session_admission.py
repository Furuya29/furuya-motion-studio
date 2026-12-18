import unittest
from chrome_session_admission import assess_existing_session, SESSION_KEY

EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE = r"E:\Example\Browser\Profiles\flow_chrome_owner"
RECORD = dict(session_key=SESSION_KEY, browser="chrome", provider="social_browser_cdp",
              state="running", interactive=True, headless=False, executable=EXE,
              profile_path=PROFILE, pid=123, port=49152)
HOST = dict(process_pid=123, listener_pid=123, listener_port=49152,
            listener_address="127.0.0.1", non_loopback_listener=False,
            process_creation_matches_record=True, owner_sid_matches=True,
            chrome_binary_trusted=True, profile_isolation_verified=True,
            resolved_paths_verified=True, process_executable=EXE,
            process_user_data_dir=PROFILE)

def assess(record=None, host=None):
    return assess_existing_session(expected_executable=EXE, expected_profile=PROFILE,
            record=RECORD if record is None else record, host=HOST if host is None else host)

class SessionAdmissionTests(unittest.TestCase):
    def test_match_is_not_authorization(self):
        r = assess()
        self.assertEqual(r["status"], "CANDIDATE_MATCHES_SUPPLIED_OBSERVATIONS")
        self.assertFalse(r["dispatch_enabled"])
        self.assertFalse(r["host_attestation_verified_here"])
        self.assertFalse(r["login_verified"])
        self.assertNotIn("port", r)

    def test_wrong_browser_or_key(self):
        for patch in ({"browser":"opera_gx"}, {"browser":"edge"},
                      {"session_key":"old_opera"}, {"headless":True},
                      {"interactive":False}, {"state":"stopped"}):
            with self.subTest(patch=patch):
                self.assertEqual(assess(record={**RECORD, **patch})["status"], "SESSION_NOT_QUALIFIED")

    def test_stale_pid_or_other_listener(self):
        for patch in ({"process_pid":124}, {"listener_pid":124}, {"listener_port":49153},
                      {"listener_address":"0.0.0.0"}, {"non_loopback_listener":True},
                      {"process_creation_matches_record":False}):
            with self.subTest(patch=patch):
                self.assertEqual(assess(host={**HOST, **patch})["status"], "SESSION_NOT_QUALIFIED")

    def test_profile_and_binary_match(self):
        for patch in ({"process_user_data_dir":r"C:\Users\Example\AppData\Local\Google\Chrome\User Data"},
                      {"process_executable":r"E:\Example\Other\chrome.exe"}):
            with self.subTest(patch=patch):
                self.assertEqual(assess(host={**HOST, **patch})["status"], "SESSION_NOT_QUALIFIED")

    def test_required_host_checks_fail_closed(self):
        for k in ("owner_sid_matches","chrome_binary_trusted","profile_isolation_verified",
                  "resolved_paths_verified","process_creation_matches_record"):
            with self.subTest(k=k):
                incomplete = {key:value for key,value in HOST.items() if key != k}
                self.assertEqual(assess(host=incomplete)["status"], "SESSION_NOT_QUALIFIED")

    def test_no_numeric_coercion(self):
        for k, v in (("pid",True),("port","49152"),("port",80)):
            with self.subTest(k=k,v=v):
                self.assertEqual(assess(record={**RECORD,k:v})["status"], "SESSION_NOT_QUALIFIED")

    def test_malformed_data(self):
        for data in ({}, [], {"pid":123}):
            self.assertEqual(assess(record=data)["status"], "SESSION_NOT_QUALIFIED")
            self.assertEqual(assess(host=data)["status"], "SESSION_NOT_QUALIFIED")

if __name__ == "__main__":
    unittest.main()

"""Static provider candidate review; no browser or account accesses."""
import unittest
from dataclasses import replace

from flow_contract import FlowContractError
from provider_candidates import CANDIDATES, NANO_BANANA_3, evaluate_candidate


class ProviderCandidateTests(unittest.TestCase):
    def test_two_repositories_are_pinned(self):
        self.assertEqual(len(CANDIDATES), 2)
        for candidate in CANDIDATES:
            self.assertEqual(len(candidate.source_commit), 40)
            self.assertTrue(candidate.uses_browser_session)
            self.assertFalse(candidate.requires_google_api_key)
            self.assertTrue(candidate.upstream_warns_terms_risk)

    def test_absence_of_observation_cannot_grant_access(self):
        for candidate in CANDIDATES:
            report = evaluate_candidate(candidate)
            self.assertFalse(report["ready_for_dispatch"])
            self.assertFalse(report["nano_banana_3_verified_on_device"])
            self.assertFalse(report["source_security_review_complete"])

    def test_generated_mock_observation_does_not_become_verified(self):
        report = evaluate_candidate(CANDIDATES[0], {"models": [NANO_BANANA_3]})
        self.assertTrue(report["nano_banana_3_claimed_in_mock_observation"])
        self.assertFalse(report["nano_banana_3_verified_on_device"])
        self.assertFalse(report["chrome_session_connected"])
        self.assertFalse(report["ready_for_dispatch"])

    def test_no_implicit_region_or_layer_support(self):
        for candidate in CANDIDATES:
            report = evaluate_candidate(candidate, {"models": [NANO_BANANA_3], "region_selection": True, "layer_edit": True})
            self.assertFalse(report["region_selection_verified_on_device"])
            self.assertFalse(report["layer_edit_verified_on_device"])

    def test_reject_unpinned_candidate(self):
        with self.assertRaises(FlowContractError):
            evaluate_candidate(replace(CANDIDATES[0], source_commit="main"))

    def test_reject_unknown_advertised_action(self):
        with self.assertRaises(FlowContractError):
            evaluate_candidate(replace(CANDIDATES[0], claimed_actions=("arbitrary_shell",)))


if __name__ == "__main__":
    unittest.main()

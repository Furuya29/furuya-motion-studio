"""Offline tests. python -m unittest discover -s integrations/google_flow -p 'test_*.py' -v"""
import unittest
from flow_contract import FlowContractError, plan_for_provider, request_from_dict

ALIAS = "owner_google_flow"
CID = "flow-noly-001"
BASE = {"account_alias": ALIAS, "correlation_id": CID}
READ_CAP = {"verified_account_alias": ALIAS, "authenticated": True}


class FlowContractTests(unittest.TestCase):
    def test_read_only_inspect(self):
        r = request_from_dict({**BASE, "operation": "inspect_account"})
        plan = plan_for_provider(r, READ_CAP)
        self.assertFalse(plan["dispatch_enabled"])
        self.assertEqual(plan["request"]["operation"], "inspect_account")
        self.assertIsNone(plan["provider_tool"])

    def test_reject_unknown_operation(self):
        with self.assertRaises(FlowContractError):
            request_from_dict({**BASE, "operation": "run_shell"})

    def test_reject_unexpected_secret_field(self):
        with self.assertRaises(FlowContractError):
            request_from_dict({**BASE, "operation": "inspect_account", "google_cookie": "x"})

    def test_refuse_generation_without_quote_and_receipt(self):
        with self.assertRaises(FlowContractError):
            request_from_dict({**BASE, "operation": "generate_image", "model_id": "nano-banana-3", "prompt": "Test"})

    def test_refuse_implicit_model_substitution(self):
        r = self._image_request()
        with self.assertRaises(FlowContractError):
            plan_for_provider(r, {**self._cap(), "model_ids": ["nano-banana-2"]})

    def test_refuse_unknown_or_higher_price(self):
        r = self._image_request()
        for price in (None, 2, "0", -1, True):
            with self.subTest(price=price), self.assertRaises(FlowContractError):
                plan_for_provider(r, {**self._cap(), "quoted_credit_cost": price})

    def test_refuse_wrong_account(self):
        with self.assertRaises(FlowContractError):
            plan_for_provider(self._image_request(), {**self._cap(), "verified_account_alias": "other_account"})

    def test_refuse_unverified_receipt(self):
        with self.assertRaises(FlowContractError):
            plan_for_provider(self._image_request(), {**self._cap(), "valid_pcra_authorization_receipt_id": "different"})

    def test_authorized_plan_still_never_dispatches(self):
        plan = plan_for_provider(self._image_request(), self._cap())
        self.assertFalse(plan["dispatch_enabled"])
        self.assertIsNone(plan["provider_tool"])
        self.assertEqual(plan["request"]["model_id"], "nano-banana-3")
        self.assertEqual(len(plan["sha256"]), 64)

    def test_download_needs_receipt(self):
        with self.assertRaises(FlowContractError):
            request_from_dict({**BASE, "operation": "download", "asset_id": "asset-1"})

    def test_status_needs_asset(self):
        with self.assertRaises(FlowContractError):
            request_from_dict({**BASE, "operation": "job_status"})

    def test_readonly_rejects_credit_receipt(self):
        with self.assertRaises(FlowContractError):
            request_from_dict({**BASE, "operation": "inspect_account", "approved_quote_id": "x"})

    def test_reject_injection_in_alias(self):
        with self.assertRaises(FlowContractError):
            request_from_dict({"operation": "inspect_account", "account_alias": "../../cookies", "correlation_id": CID})

    def test_reject_unexpected_operation(self):
        with self.assertRaises(FlowContractError):
            request_from_dict({**BASE, "operation": "inspect_account", "password": "x"})

    def _image_request(self):
        return request_from_dict({**BASE, "operation": "generate_image", "model_id": "nano-banana-3",
                                  "prompt": "Edit Nolýrien image", "approved_quote_id": "quote-001",
                                  "approved_max_credits": 1, "authorization_receipt_id": "receipt-001"})

    def _cap(self):
        return {**READ_CAP, "model_ids": ["nano-banana-3"], "approved_quote_id": "quote-001",
                "quoted_credit_cost": 0, "valid_pcra_authorization_receipt_id": "receipt-001"}


if __name__ == "__main__":
    unittest.main()

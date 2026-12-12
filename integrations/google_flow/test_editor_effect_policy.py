import unittest
from flow_contract import FlowContractError
from editor_effect_policy import classify_editor_intent

class EditorEffectPolicyTests(unittest.TestCase):
    def test_observe_is_inert(self):
        p = classify_editor_intent("observe_editor")
        self.assertEqual(p["effect"], "observe")
        self.assertFalse(p["dispatch_enabled"])

    def test_selection_is_not_readonly(self):
        p = classify_editor_intent("select_region")
        self.assertTrue(p["requires_effect_authorization"])
        self.assertTrue(p["requires_live_selector_qualification"])

    def test_immediate_effects(self):
        for intent in ("extract_object", "remove_background"):
            with self.subTest(intent=intent):
                p = classify_editor_intent(intent)
                self.assertTrue(p["requires_live_quota_and_quote"])
                self.assertTrue(p["requires_reconciliation_before_retry"])
                self.assertFalse(p["dispatch_enabled"])

    def test_apply_and_generate(self):
        for intent in ("apply_changes", "generate"):
            self.assertEqual(classify_editor_intent(intent)["quota_bucket_family"], "image_generation")

    def test_tool_buckets(self):
        self.assertEqual(classify_editor_intent("image_extract_tool")["quota_bucket_family"], "image_extract")
        self.assertEqual(classify_editor_intent("svg_editor_tool")["quota_bucket_family"], "svg_editor")
        self.assertEqual(classify_editor_intent("upscale")["quota_bucket_family"], "upscale")

    def test_unknown_fails_closed(self):
        for intent in ("click_anything", "Generate", "", None, []):
            with self.subTest(intent=intent), self.assertRaises(FlowContractError):
                classify_editor_intent(intent)

if __name__ == "__main__":
    unittest.main()

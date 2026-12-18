"""Inert Nano Banana 3 editor effect classification, not a provider.
Source: https://support.google.com/flow/answer/16729550?hl=en
Never infer that zero Flow credits means zero quota or permission.
"""
from flow_contract import FlowContractError

# Internal intent names, NOT actual selectors or MCP method names.
OBSERVE = frozenset({"observe_editor", "observe_model", "observe_quota"})
# Local UI effects, never proof that a particular live selector is safe.
PREPARE = frozenset({"select_object", "select_region", "prepare_edit", "prepare_color", "prepare_remove"})
# Treat all potentially effective clicks as guarded; exact UI behavior needs live QA.
EFFECT = {
    "generate": "image_generation",
    "apply_changes": "image_generation",
    "extract_object": "image_generation",
    "remove_background": "image_generation",
    "image_extract_tool": "image_extract",
    "svg_editor_tool": "svg_editor",
    "upscale": "upscale",
}

def classify_editor_intent(intent: str) -> dict:
    if not isinstance(intent, str):
        raise FlowContractError("Unknown editor intent")
    if intent in OBSERVE:
        effect, bucket = "observe", None
    elif intent in PREPARE:
        effect, bucket = "ui_preparation_unverified", None
    elif intent in EFFECT:
        effect, bucket = "quota_or_generation_effect", EFFECT[intent]
    else:
        raise FlowContractError("Unknown editor intent")
    return {
        "intent": intent,
        "effect": effect,
        "quota_bucket_family": bucket,
        "requires_live_selector_qualification": True,
        "requires_effect_authorization": effect != "observe",
        "requires_live_quota_and_quote": bucket is not None,
        "requires_reconciliation_before_retry": bucket is not None,
        "dispatch_enabled": False,
    }

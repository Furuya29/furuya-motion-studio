"""Advisory capability matrix for community Google Flow MCP servers.

No network, browser, secrets, API calls, login, installation or tool dispatch.
Only documents which capabilities have evidence and which require live proof.
The names are from upstream READMEs, not an MCP schema validation.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Mapping

from flow_contract import FlowContractError

# An illustrative model name is *not* proof of model availability on an account.
NANO_BANANA_3 = "nano-banana-3"
SUPPORTED_ACTIONS = frozenset({
    "account_inspection", "projects", "generation_image", "generation_video",
    "download", "region_selection", "layer_edit",
})


@dataclass(frozen=True)
class Candidate:
    repo: str
    source_commit: str
    uses_browser_session: bool
    requires_google_api_key: bool
    upstream_warns_terms_risk: bool
    claimed_actions: tuple[str, ...]
    note: str


CANDIDATES = (
    Candidate(
        repo="felipedamacenoteodoro/mcp-google-flow",
        source_commit="b845281285a8207c0335a96bd4bfc72147e74a49",
        uses_browser_session=True, requires_google_api_key=False,
        upstream_warns_terms_risk=True,
        claimed_actions=("account_inspection", "projects", "generation_image", "generation_video", "download"),
        note="Chrome dedicated profile; quote-based user approval. Exact Nano Banana 3 editor is unverified.",
    ),
    Candidate(
        repo="miyakejima/google-flow-mcp",
        source_commit="de79f279ac65404cf81cf39fd46f99b611231dcc",
        uses_browser_session=True, requires_google_api_key=False,
        upstream_warns_terms_risk=True,
        claimed_actions=("account_inspection", "projects", "generation_image", "generation_video", "download"),
        note="Alpha; browser extension passes session cookies to localhost bridge after consent. Audit first.",
    ),
)


def evaluate_candidate(candidate: Candidate, observation: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Read-only readiness report, not an installation or execution approval.

    An observation must be produced independently by a trusted, authenticated
    PCRA read-only probe. Never trust a generated observation as authorization.
    """
    if set(candidate.claimed_actions) - SUPPORTED_ACTIONS:
        raise FlowContractError("Unknown community MCP operation")
    if not candidate.repo or len(candidate.source_commit) != 40 or not all(c in "0123456789abcdef" for c in candidate.source_commit):
        raise FlowContractError("Upstream source not pinned")
    observed = observation or {}
    # All runtime gates are explicitly false until the real PCRA inspection.
    # Observation contents cannot activate the adapter.
    exact_model = observed.get("models") if isinstance(observed.get("models"), list) else []
    exact_model_visible = NANO_BANANA_3 in exact_model
    return {
        "candidate": asdict(candidate),
        "source_pinned": True,
        "source_security_review_complete": False,
        "google_terms_review_complete": False,
        "pcrA_runtime_approved": False,
        "chrome_session_connected": False,
        "nano_banana_3_claimed_in_mock_observation": exact_model_visible,
        "nano_banana_3_verified_on_device": False,
        "region_selection_verified_on_device": False,
        "layer_edit_verified_on_device": False,
        "user_approved_installation": False,
        "ready_for_dispatch": False,
        "notice": "No browser, Google Flow account, credit, PCRA job or MCP method was contacted.",
    }

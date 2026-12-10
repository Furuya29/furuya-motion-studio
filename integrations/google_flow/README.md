# Google Flow / Nano Banana 3 — staged MCP adapter (NOT ACTIVE)

**Status:** Offline contract and tests only. No Google account, browser session, cookies, existing Flow subscription, MCP transport, PCRA runtime, or local Windows host is connected by this code. The module produces **non-executable plans**, always `dispatch_enabled=false`; it is NOT yet a working MCP server.

## Purpose

Prepare the architecture `ChatGPT normal → existing PCRA GitHub+Cloudflare → local PCRA MCP orchestrator → audited Google Flow MCP → user-owned Chrome session → subscription-based Nano Banana 3 / Veo / Omni → private Aenvarath media` while leaving all higher-priority PCRA work intact. No additional API billing is proposed.

Aenvarath's private character references, prompts containing unreleased lore, Google cookies, account details and output media must NOT be committed to this public repository. Blender, 2D keyframes and RGB MoCap remain complementary; image/video generation does not replace actual editable 3D animation.

## Delivered here

- `flow_contract.py`: strict typed allowlist for read-only account inspection, project listing and job status; staged image/video generation, asset downloads; model identity, quote, credit ceiling, receipt and account identity checks; deterministic SHA256 request identifier.
- `test_flow_contract.py`: local stdlib unit tests with fake account capabilities, zero network or credit use.
- Run: `python -m unittest discover -s integrations/google_flow -p 'test_*.py' -v`.
- No dispatch implemented. This staging code cannot invoke Google or PCRA.

## Community servers to audit later (no dependency installed)

- [mcp-google-flow](https://github.com/felipedamacenoteodoro/mcp-google-flow): local Chrome/CDP, MCP, account-scoped operations and quote-bound credit limits. Independent/unofficial; README explicitly warns Google automation may conflict with Terms and cause restrictions.
- [google-flow-mcp](https://github.com/miyakejima/google-flow-mcp): alpha stdio MCP, account model discovery and local session bridge. Extension cookie handling and auto-approval controls require special security review.

**Do not assume these projects already support Nano Banana 3's select/area-edit/layer UI, launched December 8, 2026.** Capability must be verified live, per model and per account. Do not bypass CAPTCHA, bot protections, quotas or account restrictions.

## Promotion gates

1. The PCRA's existing [OS #320](https://github.com/Furuya29/desktop-tutorial/issues/320) and owner authorization/release prerequisites are genuinely ready; no reordering current work, no second launcher, no new transport, no direct changes to kernel, OwnerSeal, HOLD, or Gen21/22/23.
2. Audit third-party source, dependencies, licenses and applicable Google terms. Choose one version pinned by commit SHA, isolate Chrome profile, lock CDP to loopback, and maintain uninstall/rollback.
3. Actual PCRA MCP client must mediate every invocation with authenticated typed grants, immutable job correlation and real receipts. `plan_for_provider` is not authorization: its provider claims must be verified by trusted PCRA code, not by the browser response or model-generated JSON.
4. Read-only capabilities probe: account, subscription tier, precise Nano Banana 3 model label, supported editing tools, quota, credit prices, session.
5. Once read-only passes, an expressly authorized low-budget test edits one region of a canonical art reference; save image, prompt, model, before/after QA, usage and PCRA receipt. Fail closed if interface changes; never silently switch model.

## Source of truth

- Existing art architecture and prior studies in the animation PR #13 remain intact.
- [PCRA entrypoint](https://github.com/Furuya29/desktop-tutorial/blob/main/PCRA_START_HERE.md), PCRA [PR #341](https://github.com/Furuya29/desktop-tutorial/pull/341) and backlog [#320](https://github.com/Furuya29/desktop-tutorial/issues/320) prevail; no runtime activation implied by this draft.
- Google consumer subscription is separate from the paid Gemini API. Prefer user-owned Flow quotas when permitted, never promise free/unlimited credits.

**Scope boundary:** this PR may be reviewed independently, but must NOT be merged or enabled automatically; no Windows changes occurred.

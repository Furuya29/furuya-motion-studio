# Google Flow / Nano Banana 3 — staged MCP adapter (NOT ACTIVE)

The MCP contract keeps `dispatch_enabled=false`. A separate owner-side Python adapter can qualify a Windows host and request a first interactive Chrome session through the existing PCRA provider. It requires the private host's grants and an explicit local owner action. This draft has no registered remote action or live account integration. See [Windows qualification and motion-reference QA](CHROME_OWNER_AND_MOTION_QA.md).

## Purpose

Prepare the architecture `ChatGPT normal → existing PCRA GitHub+Cloudflare → local PCRA MCP orchestrator → audited Google Flow MCP → user-owned Chrome session → subscription-based Nano Banana 3 / Veo / Omni → private Aenvarath media` while leaving all higher-priority PCRA work intact. No additional API billing is proposed.

Aenvarath's private character references, prompts containing unreleased lore, Google cookies, account details and output media must NOT be committed to this public repository. Blender, 2D keyframes and RGB MoCap remain complementary; image/video generation does not replace actual editable 3D animation.

## Delivered here

- `flow_contract.py`: strict typed allowlist for read-only account inspection, project listing and job status; staged image/video generation, asset downloads; model identity, quote, credit ceiling, receipt and account identity checks; deterministic SHA256 request identifier.
- `test_flow_contract.py`: local stdlib unit tests with fake account capabilities, zero network or credit use.
- Run: `python -m unittest discover -s integrations/google_flow -p 'test_*.py' -v`.
- No MCP dispatch. The owner adapter accepts the existing engine from the trusted host. Never pass engine callbacks or session observations through MCP.

## Community servers to audit later (no dependency installed)

- [mcp-google-flow](https://github.com/felipedamacenoteodoro/mcp-google-flow): local Chrome/CDP, MCP, account-scoped operations and quote-bound credit limits. Independent/unofficial; README explicitly warns Google automation may conflict with Terms and cause restrictions.
- [google-flow-mcp](https://github.com/miyakejima/google-flow-mcp): alpha stdio MCP, account model discovery and local session bridge. Extension cookie handling and auto-approval controls require special security review.

**Do not assume these projects already support Nano Banana 3's select/area-edit/layer UI, launched December 8, 2026.** Capability must be verified live, per model and per account. Do not bypass CAPTCHA, bot protections, quotas or account restrictions.

## Promotion gates

1. The PCRA's existing [OS #320](https://github.com/Furuya29/desktop-tutorial/issues/320) and owner authorization/release prerequisites are genuinely ready; no reordering current work, no second launcher, no new transport, no direct changes to kernel, OwnerSeal, HOLD, or Gen21/22/23.
2. Audit third-party source, dependencies, licenses and applicable Google terms. Choose one version pinned by commit SHA, isolate Chrome profile, lock CDP to loopback, and maintain uninstall/rollback.
3. Actual PCRA MCP client must mediate every invocation with authenticated typed grants, immutable job correlation and real receipts. `plan_for_provider` is not authorization: its provider claims must be verified by trusted PCRA code, not by the browser response or model-generated JSON.
4. Read-only capabilities probe: account, subscription tier, precise Nano Banana 3 model label, supported editing tools, quota, credit prices, session.
5. Once read-only passes, an expressly authorized low-budget test edits one region of a disposable, non-canonical asset; save image, prompt, model, before/after QA, usage and PCRA receipt. Fail closed if interface changes; never silently switch model.

## Source of truth

- Existing art architecture and prior studies in the animation PR #13 remain intact.
- [PCRA entrypoint](https://github.com/Furuya29/desktop-tutorial/blob/main/PCRA_START_HERE.md), PCRA [PR #341](https://github.com/Furuya29/desktop-tutorial/pull/341) and backlog [#320](https://github.com/Furuya29/desktop-tutorial/issues/320) prevail; no runtime activation implied by this draft.
- Google consumer subscription is separate from the paid Gemini API. Prefer user-owned Flow quotas when permitted, never promise free/unlimited credits.

**Scope boundary:** this PR may be reviewed independently, but must NOT be merged or enabled automatically; no Windows changes occurred.

## Offline QA evidence — 10 December 2026

- Earlier PR text claimed "13 tests passed", but **no test execution evidence existed at the time**; the original test module actually contained **14** tests. That statement was unverified and is superseded.
- GitHub Actions workflow `.github/workflows/flow_mcp_offline_qa.yml` uses the hosted runner, a read-only checkout and Python standard library only. It does not contact Google Flow, authenticate PCRA or consume credits.
- [GitHub Actions run 48580581750](https://github.com/Furuya29/furuya-motion-studio/actions/runs/48580581750), job 149272889744, **completed successfully**, with log containing `Ran 20 tests in 0.001s / OK` and successful `python3 -m compileall`. The 20 comprise 14 contract checks and six new provider-candidate checks. This is **offline validation only**, not integration QA.
- A newer commit or branch change needs its own CI run; do not reuse a previous green run as proof of a later SHA.

## Vendor model/editor boundary

- `provider_candidates.py` enumerates two source-pinned upstream READMEs with their declared capabilities; it does **not audit their full source or dependencies** and does not install either one. The candidate evaluator always returns `ready_for_dispatch=false`, even when supplied with a fabricated Nano Banana 3 model list or claimed region-selection capability.
- The Flow GUI on the user's mobile screen displays Nano Banana 3, but a PC/MCP capability probe is still necessary. Browser-app controls may differ from desktop, and upstream README screenshots/examples may refer to older Nano Banana models.
- **The desired per-body-region edit and two-reference anatomy workflow is not yet proven supported by either MCP integration.** It must be tested separately from ordinary image generation; otherwise stop and request manual operation rather than silently generating an unrelated image.
- Quoted costs, actual account identity, signed authorization and media/file hashes must be verified by a trusted execution component; untrusted browser text or a ChatGPT-produced JSON payload cannot grant permission.

## Chrome migration (12 December 2026)

The owner explicitly replaced **Opera GX with installed Google Chrome** because Opera GX was consuming excessive RAM and disk. We located the **previously working** CDP/Flow/FFmpeg automation and evidence in the PCRA's private PR #44 rather than rewriting it. The Windows adapter reuses the v0.13 CDP engine. Historical Opera sessions remain separate.

- [Chrome migration runbook](CHROME_MIGRATION_RUNBOOK_2026-12-12.md): exact source provenance, Chrome 136+ dedicated-profile requirement, dynamic localhost port, no default Chrome restart, no Opera cookie copying, no additional paid API, no duplicate browser launcher, preserve old Opera data, staged promotion gates.
- `chrome_migration.py` + `test_chrome_migration.py`: **inert launch preview**, profile separation and bounded Flow tab/WebSocket snapshot validation.
- `chrome_cdp_probe.py` + `test_chrome_cdp_probe.py`: **read-only local CDP target discovery** with redirects and HTTP proxies disabled, no DOM interaction, no login inspection and no generation.
- No adapter is installed in the PCRA runtime. Real owner-attested session identity and scoped receipts are still required.
- The Chrome normal profile remains untouched; any automation profile is distinct and will require interactive Google login if not already provisioned. Reusing the installed executable saves a duplicate browser installation but does not promise zero added profile storage or RAM.

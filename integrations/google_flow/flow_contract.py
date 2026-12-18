"""Offline, fail-closed Flow MCP orchestration contract.

This module does not connect to Google, spend credits, access credentials,
install a server, or invoke PCRA. A trusted PCRA provider must execute plans
only after the associated grants and receipts are verified.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
import json
import re
from typing import Any, Mapping


class FlowContractError(ValueError):
    """Invalid or unauthorized request."""


class Operation(str, Enum):
    INSPECT = "inspect_account"
    LIST_PROJECTS = "list_projects"
    GENERATE_IMAGE = "generate_image"
    GENERATE_VIDEO = "generate_video"
    JOB_STATUS = "job_status"
    DOWNLOAD = "download"


READ_ONLY = frozenset({Operation.INSPECT, Operation.LIST_PROJECTS, Operation.JOB_STATUS})
GENERATIVE = frozenset({Operation.GENERATE_IMAGE, Operation.GENERATE_VIDEO})
# Actual MCP methods are server-specific. No implicit fallback.
MODEL_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,79}$")
SAFE_ALIAS = re.compile(r"^[A-Za-z][A-Za-z0-9_-]{0,63}$")
SAFE_JOB = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}$")
MAX_PROMPT = 12000


@dataclass(frozen=True)
class Request:
    operation: Operation
    account_alias: str
    correlation_id: str
    model_id: str | None = None
    prompt: str | None = None
    asset_id: str | None = None
    project_id: str | None = None
    approved_quote_id: str | None = None
    approved_max_credits: int | None = None
    authorization_receipt_id: str | None = None


def _allowed_str(value: Any, pattern: re.Pattern[str], label: str) -> str:
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise FlowContractError(f"Invalid {label}")
    return value


def request_from_dict(data: Mapping[str, Any]) -> Request:
    if not isinstance(data, Mapping):
        raise FlowContractError("Request must be an object")
    fields = frozenset(Request.__dataclass_fields__)
    if unknown := (set(data) - fields):
        raise FlowContractError(f"Unexpected fields: {', '.join(sorted(map(str, unknown)))}")
    try:
        operation = Operation(data["operation"])
    except (KeyError, ValueError, TypeError) as error:
        raise FlowContractError("Unsupported operation") from error
    alias = _allowed_str(data.get("account_alias"), SAFE_ALIAS, "account_alias")
    cid = _allowed_str(data.get("correlation_id"), SAFE_JOB, "correlation_id")
    model = data.get("model_id")
    prompt = data.get("prompt")
    asset = data.get("asset_id")
    project = data.get("project_id")
    quote = data.get("approved_quote_id")
    credits = data.get("approved_max_credits")
    receipt = data.get("authorization_receipt_id")

    for label, value in (("model_id", model), ("asset_id", asset), ("project_id", project),
                         ("approved_quote_id", quote), ("authorization_receipt_id", receipt)):
        if value is not None:
            _allowed_str(value, MODEL_PATTERN if label == "model_id" else SAFE_JOB, label)
    if prompt is not None and (not isinstance(prompt, str) or not prompt.strip() or len(prompt) > MAX_PROMPT):
        raise FlowContractError("Invalid prompt")
    if credits is not None and (type(credits) is not int or credits < 0 or credits > 10000):
        raise FlowContractError("Invalid credit ceiling")

    if operation in READ_ONLY:
        if any(v is not None for v in (model, prompt, quote, credits, receipt)):
            raise FlowContractError("Read-only request cannot contain generation or authorization parameters")
    elif operation in GENERATIVE:
        if not model or not prompt:
            raise FlowContractError("Generation requires explicit model_id and prompt")
        if not quote or credits is None or not receipt:
            raise FlowContractError("Generation requires approved quote, credit ceiling and PCRA authorization receipt")
    elif operation is Operation.DOWNLOAD:
        if not asset or not receipt:
            raise FlowContractError("Download requires asset_id and PCRA authorization receipt")
        if quote is not None or credits is not None or model is not None or prompt is not None:
            raise FlowContractError("Download cannot contain generation instructions")
    if operation is Operation.JOB_STATUS and not asset:
        raise FlowContractError("Job status requires asset_id")
    return Request(operation=operation, account_alias=alias, correlation_id=cid,
                   model_id=model, prompt=prompt, asset_id=asset, project_id=project,
                   approved_quote_id=quote, approved_max_credits=credits,
                   authorization_receipt_id=receipt)


def plan_for_provider(req: Request, capabilities: Mapping[str, Any]) -> dict[str, Any]:
    """Produce a deterministic proposal, never execute it.

    Provider must supply capabilities discovered from the LIVE account and
    verified by PCRA, including model IDs, quota and authorization validity.
    """
    if capabilities.get("verified_account_alias") != req.account_alias:
        raise FlowContractError("Account not verified")
    if capabilities.get("authenticated") is not True:
        raise FlowContractError("Authenticated session not confirmed")
    available = capabilities.get("model_ids")
    if req.operation in GENERATIVE:
        if not isinstance(available, list) or req.model_id not in available:
            raise FlowContractError("Requested model not advertised by authenticated account")
        if capabilities.get("approved_quote_id") != req.approved_quote_id:
            raise FlowContractError("Approved quote does not match live provider quote")
        charge = capabilities.get("quoted_credit_cost")
        if type(charge) is not int or charge < 0 or charge > req.approved_max_credits:
            raise FlowContractError("Unknown price or approved credit ceiling exceeded")
        if capabilities.get("valid_pcra_authorization_receipt_id") != req.authorization_receipt_id:
            raise FlowContractError("Authorization receipt is not verified")
    if req.operation == Operation.DOWNLOAD and capabilities.get("valid_pcra_authorization_receipt_id") != req.authorization_receipt_id:
        raise FlowContractError("Download authorization receipt is not verified")
    body = {"operation": req.operation.value, "account_alias": req.account_alias,
            "correlation_id": req.correlation_id, "project_id": req.project_id,
            "asset_id": req.asset_id, "model_id": req.model_id, "prompt": req.prompt,
            "approved_quote_id": req.approved_quote_id,
            "approved_max_credits": req.approved_max_credits,
            "authorization_receipt_id": req.authorization_receipt_id}
    payload = {key: value for key, value in body.items() if value is not None}
    digest = sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return {"schema": "aenvarath.flow.staged.v1", "dispatch_enabled": False,
            "provider_tool": None, "request": payload, "sha256": digest,
            "note": "Staged contract only. Bind audited MCP method and PCRA grant in a later release."}

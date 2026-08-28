"""Resolve did:agent identifiers from local DID documents."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from agentid.models import DidDocument


class ResolutionError(ValueError):
    """Raised when a DID document cannot be resolved."""


def resolve_from_file(path: str | Path) -> DidDocument:
    """Load and validate a DID document from a JSON file."""
    file_path = Path(path)
    if not file_path.exists():
        raise ResolutionError(f"DID document not found: {file_path}")

    try:
        payload: dict[str, Any] = json.loads(file_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ResolutionError(f"Invalid JSON in DID document: {file_path}") from exc

    return resolve_from_dict(payload)


def resolve_from_dict(payload: dict[str, Any]) -> DidDocument:
    """Validate a DID document dictionary."""
    agent_id = payload.get("id")
    if not isinstance(agent_id, str) or not agent_id.startswith("did:agent:"):
        raise ResolutionError("DID document id must be a did:agent URI")

    methods = payload.get("verificationMethod", [])
    if not methods:
        raise ResolutionError("DID document must contain at least one verificationMethod")

    return DidDocument.from_dict(payload)

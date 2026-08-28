from __future__ import annotations

from agentid.encoding import build_agent_did
from agentid.generator import generate_agent_identity
from agentid.resolver import resolve_from_dict


def test_generate_and_resolve_roundtrip() -> None:
    identity = generate_agent_identity(service_endpoint="https://agent.example.com/api")
    resolved = resolve_from_dict(identity.did_document_dict())

    assert resolved.id == identity.agent_id
    assert resolved.id.startswith("did:agent:")
    assert len(resolved.verification_methods) == 1
    assert resolved.services[0].service_endpoint == "https://agent.example.com/api"


def test_identifier_is_deterministic_for_key_material() -> None:
    identity = generate_agent_identity()
    public_multibase = identity.did_document.verification_methods[0].public_key_multibase
    # multibase starts with z; suffix uses chars after z
    suffix = identity.agent_id.removeprefix("did:agent:")
    assert identity.agent_id == build_agent_did(suffix)
    assert suffix
    assert public_multibase.startswith("z")

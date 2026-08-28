"""Generate did:agent identities and DID documents."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from agentid.encoding import build_agent_did, encode_multibase_ed25519, identifier_from_public_key
from agentid.models import DidDocument, ServiceEndpoint, VerificationMethod


@dataclass
class AgentIdentity:
    """A generated AgentID with keys and DID document."""

    agent_id: str
    did_document: DidDocument
    private_key_pem: bytes

    def did_document_dict(self) -> dict[str, Any]:
        return self.did_document.to_dict()

    def save(self, output_dir: str | Path) -> tuple[Path, Path]:
        """Persist DID document and private key PEM to disk."""
        directory = Path(output_dir)
        directory.mkdir(parents=True, exist_ok=True)

        document_path = directory / "did-document.json"
        key_path = directory / "private-key.pem"

        document_path.write_text(
            json.dumps(self.did_document_dict(), indent=2) + "\n",
            encoding="utf-8",
        )
        key_path.write_bytes(self.private_key_pem)
        return document_path, key_path


def generate_agent_identity(
    *,
    display_name: str | None = None,
    service_endpoint: str | None = None,
    also_known_as: str | None = None,
) -> AgentIdentity:
    """Create a new did:agent identity with an Ed25519 key pair."""
    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key()
    public_bytes = public_key.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )

    identifier_suffix = identifier_from_public_key(public_bytes)
    agent_id = build_agent_did(identifier_suffix)
    key_id = f"{agent_id}#key-1"
    public_key_multibase = encode_multibase_ed25519(public_bytes)

    services: list[ServiceEndpoint] = []
    if service_endpoint:
        services.append(
            ServiceEndpoint(
                id=f"{agent_id}#agent-endpoint",
                type="AgentEndpoint",
                service_endpoint=service_endpoint,
            )
        )

    aliases: list[str] = []
    if also_known_as:
        aliases.append(also_known_as)

    did_document = DidDocument(
        id=agent_id,
        verification_methods=[
            VerificationMethod(
                id=key_id,
                type="Ed25519VerificationKey2020",
                controller=agent_id,
                public_key_multibase=public_key_multibase,
            )
        ],
        authentication=[key_id],
        services=services,
        also_known_as=aliases,
    )

    if display_name:
        # Display name is not part of the DID core spec; callers may embed it elsewhere.
        pass

    private_key_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )

    return AgentIdentity(
        agent_id=agent_id,
        did_document=did_document,
        private_key_pem=private_key_pem,
    )

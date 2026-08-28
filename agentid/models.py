"""Typed models for AgentID DID documents."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class VerificationMethod:
    """A verification method entry inside a DID document."""

    id: str
    type: str
    controller: str
    public_key_multibase: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type,
            "controller": self.controller,
            "publicKeyMultibase": self.public_key_multibase,
        }


@dataclass
class ServiceEndpoint:
    """Optional service endpoint advertised by an agent."""

    id: str
    type: str
    service_endpoint: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type,
            "serviceEndpoint": self.service_endpoint,
        }


@dataclass
class DidDocument:
    """W3C DID document for did:agent."""

    id: str
    verification_methods: list[VerificationMethod] = field(default_factory=list)
    authentication: list[str] = field(default_factory=list)
    services: list[ServiceEndpoint] = field(default_factory=list)
    also_known_as: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "@context": "https://www.w3.org/ns/did/v1",
            "id": self.id,
            "verificationMethod": [item.to_dict() for item in self.verification_methods],
            "authentication": list(self.authentication),
        }
        if self.services:
            payload["service"] = [item.to_dict() for item in self.services]
        if self.also_known_as:
            payload["alsoKnownAs"] = list(self.also_known_as)
        return payload

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "DidDocument":
        verification_methods = [
            VerificationMethod(
                id=item["id"],
                type=item["type"],
                controller=item["controller"],
                public_key_multibase=item["publicKeyMultibase"],
            )
            for item in payload.get("verificationMethod", [])
        ]
        services = [
            ServiceEndpoint(
                id=item["id"],
                type=item["type"],
                service_endpoint=item["serviceEndpoint"],
            )
            for item in payload.get("service", [])
        ]
        return cls(
            id=payload["id"],
            verification_methods=verification_methods,
            authentication=list(payload.get("authentication", [])),
            services=services,
            also_known_as=list(payload.get("alsoKnownAs", [])),
        )

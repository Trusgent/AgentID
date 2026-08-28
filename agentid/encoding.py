"""Multibase helpers for AgentID public key material."""

from __future__ import annotations

import base58


def encode_multibase_ed25519(public_key_bytes: bytes) -> str:
    """Encode raw Ed25519 public key bytes as multibase (base58-btc, prefix z)."""
    if len(public_key_bytes) != 32:
        raise ValueError("Ed25519 public keys must be 32 bytes")
    # 0xed01 multicodec prefix for Ed25519 public key
    prefixed = bytes([0xED, 0x01]) + public_key_bytes
    return "z" + base58.b58encode(prefixed).decode("ascii")


def identifier_from_public_key(public_key_bytes: bytes) -> str:
    """Derive the did:agent identifier suffix from an Ed25519 public key."""
    multibase = encode_multibase_ed25519(public_key_bytes)
    return multibase[1:13]


def build_agent_did(identifier_suffix: str) -> str:
    """Build a full did:agent URI from the identifier suffix."""
    if not identifier_suffix:
        raise ValueError("identifier suffix must not be empty")
    return f"did:agent:{identifier_suffix}"

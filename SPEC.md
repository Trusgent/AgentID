# AgentID Specification (v0.1)

Status: Draft  
License: Apache-2.0

## Overview

AgentID defines the `did:agent` method — a lightweight decentralized identifier for AI agents.
It is designed to interoperate with W3C DID Core and Ed25519 verification keys.

## Identifier Format

```
did:agent:<identifier-suffix>
```

Example:

```
did:agent:7f9c2ba4e6d8
```

The suffix is derived from the first 12 characters of the base58-btc encoding of the
multicodec-prefixed Ed25519 public key (prefix `0xed 0x01`).

## DID Document

Each AgentID resolves to a JSON DID document with:

- `@context`: `https://www.w3.org/ns/did/v1`
- `id`: the `did:agent` URI
- `verificationMethod`: at least one `Ed25519VerificationKey2020`
- `authentication`: references to verification methods
- optional `service` entries for agent endpoints
- optional `alsoKnownAs` links to external profiles or cards

## Security Notes

- Private keys must never be committed to source control.
- Key rotation requires publishing an updated DID document.
- Resolution in v0.1 is file-based; HTTP resolution may be added in later versions.

## Reference Implementation

```bash
python cli.py generate --name "Demo Agent" --service-endpoint https://agent.example.com/api
python cli.py resolve --file did-document.json
```

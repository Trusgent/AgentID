#!/usr/bin/env python3
"""Command-line interface for AgentID."""

from __future__ import annotations

import argparse
import json
import sys

from agentid.generator import generate_agent_identity
from agentid.resolver import ResolutionError, resolve_from_file


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agentid",
        description="Generate and resolve did:agent identities for AI agents.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    generate_parser = subparsers.add_parser("generate", help="Generate a new AgentID")
    generate_parser.add_argument("--name", help="Optional display name for logging only")
    generate_parser.add_argument("--service-endpoint", help="Optional HTTPS agent endpoint")
    generate_parser.add_argument("--also-known-as", help="Optional linked URI or web profile")
    generate_parser.add_argument(
        "--output-dir",
        default=".",
        help="Directory for did-document.json and private-key.pem",
    )

    resolve_parser = subparsers.add_parser("resolve", help="Resolve a DID document from disk")
    resolve_parser.add_argument("--file", required=True, help="Path to did-document.json")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "generate":
        identity = generate_agent_identity(
            display_name=args.name,
            service_endpoint=args.service_endpoint,
            also_known_as=args.also_known_as,
        )
        document_path, key_path = identity.save(args.output_dir)
        print(f"AgentID: {identity.agent_id}")
        if args.name:
            print(f"Display name: {args.name}")
        print(f"DID document: {document_path}")
        print(f"Private key: {key_path}")
        return 0

    if args.command == "resolve":
        try:
            document = resolve_from_file(args.file)
        except ResolutionError as exc:
            print(f"Resolution failed: {exc}", file=sys.stderr)
            return 1
        print(json.dumps(document.to_dict(), indent=2))
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

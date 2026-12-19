"""Command-line interface for lexblame (9 subcommands)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .lex_engine import audit_regulatory_bundle
from .license_guard import verify_license_token
from .rust_core import (
    audit_bibliographic_citations_raw,
    benchmark_backends,
    diff_lex_amendments_raw,
    validate_doi_raw,
    verify_isbn_raw,
    verify_issn_raw,
)


def _emit(data: Any) -> None:
    print(json.dumps(data, indent=2))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="lexblame",
        description="Regulatory amendment differ and bibliographic citation auditor.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_diff = sub.add_parser("diff-amendments", help="Diff base vs head regulatory clauses JSON")
    p_diff.add_argument("base_json", type=Path)
    p_diff.add_argument("head_json", type=Path)

    p_cit = sub.add_parser(
        "audit-citations", help="Audit DOIs, ISBNs, ISSNs, and domains in document"
    )
    p_cit.add_argument("input_file", type=Path)
    p_cit.add_argument("--allow-domain", action="append", default=[])
    p_cit.add_argument("--block-domain", action="append", default=[])

    p_doi = sub.add_parser("validate-doi", help="Validate a single DOI syntax")
    p_doi.add_argument("doi")

    p_isbn = sub.add_parser("verify-isbn", help="Verify ISBN-10 or ISBN-13 checksum")
    p_isbn.add_argument("isbn")

    p_issn = sub.add_parser("verify-issn", help="Verify ISSN Mod-11 checksum")
    p_issn.add_argument("issn")

    p_bun = sub.add_parser("audit-bundle", help="Run composite amendment diff and citation audit")
    p_bun.add_argument("--base-json", type=Path, required=True)
    p_bun.add_argument("--head-json", type=Path, required=True)
    p_bun.add_argument("--doc-file", type=Path, required=True)

    p_lic = sub.add_parser(
        "verify-license", help="Verify Community Seed or commercial license token"
    )
    p_lic.add_argument("--token", default=None)

    p_bench = sub.add_parser("benchmark", help="Benchmark Python fallback vs Pure Safe Rust worker")
    p_bench.add_argument("--iterations", type=int, default=200)

    sub.add_parser("mcp", help="Run stdio JSON-RPC 2.0 MCP server (2026-07-28)")

    args = parser.parse_args(argv)
    if args.command == "diff-amendments":
        base = json.loads(args.base_json.read_text(encoding="utf-8"))
        head = json.loads(args.head_json.read_text(encoding="utf-8"))
        _emit(diff_lex_amendments_raw(base, head))
        return 0
    if args.command == "audit-citations":
        text = args.input_file.read_text(encoding="utf-8")
        res = audit_bibliographic_citations_raw(
            text,
            allow_domains=args.allow_domain,
            block_domains=args.block_domain,
        )
        _emit(res)
        return 0 if res["ok"] else 1
    if args.command == "validate-doi":
        res = validate_doi_raw(args.doi)
        _emit(res)
        return 0 if res["valid"] else 1
    if args.command == "verify-isbn":
        res = verify_isbn_raw(args.isbn)
        _emit(res)
        return 0 if res["valid"] else 1
    if args.command == "verify-issn":
        res = verify_issn_raw(args.issn)
        _emit(res)
        return 0 if res["valid"] else 1
    if args.command == "audit-bundle":
        res = audit_regulatory_bundle(
            base_clauses=json.loads(args.base_json.read_text(encoding="utf-8")),
            head_clauses=json.loads(args.head_json.read_text(encoding="utf-8")),
            document_text=args.doc_file.read_text(encoding="utf-8"),
        )
        _emit(res)
        return 0 if res["ok"] else 1
    if args.command == "verify-license":
        _emit(verify_license_token(args.token))
        return 0
    if args.command == "benchmark":
        _emit(benchmark_backends(args.iterations))
        return 0
    if args.command == "mcp":
        from .mcp_server import run_stdio_server

        run_stdio_server()
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

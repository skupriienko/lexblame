"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28) for lexblame."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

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

SERVER_NAME = "lexblame-mcp"
SERVER_VERSION = "1.0.2"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "lex_diff_amendments",
        "description": "Diff base vs head regulatory clauses for modal shifts, numeric mutations, and blame lineage.",
        "inputSchema": {
            "type": "object",
            "required": ["base_clauses", "head_clauses"],
            "properties": {"base_clauses": {"type": "array"}, "head_clauses": {"type": "array"}},
        },
    },
    {
        "name": "lex_audit_citations",
        "description": "Audit DOIs, ISBNs, ISSNs, duplicate citations, and domain allow/blocklists.",
        "inputSchema": {
            "type": "object",
            "required": ["text"],
            "properties": {
                "text": {"type": "string"},
                "allow_domains": {"type": "array"},
                "block_domains": {"type": "array"},
            },
        },
    },
    {
        "name": "lex_validate_doi",
        "description": "Validate DOI syntax.",
        "inputSchema": {
            "type": "object",
            "required": ["doi"],
            "properties": {"doi": {"type": "string"}},
        },
    },
    {
        "name": "lex_verify_isbn",
        "description": "Verify ISBN-10 or ISBN-13 checksum.",
        "inputSchema": {
            "type": "object",
            "required": ["isbn"],
            "properties": {"isbn": {"type": "string"}},
        },
    },
    {
        "name": "lex_verify_issn",
        "description": "Verify ISSN Mod-11 checksum.",
        "inputSchema": {
            "type": "object",
            "required": ["issn"],
            "properties": {"issn": {"type": "string"}},
        },
    },
    {
        "name": "lex_audit_bundle",
        "description": "Run composite regulatory amendment diff and bibliographic citation audit.",
        "inputSchema": {
            "type": "object",
            "required": ["base_clauses", "head_clauses", "document_text"],
            "properties": {
                "base_clauses": {"type": "array"},
                "head_clauses": {"type": "array"},
                "document_text": {"type": "string"},
            },
        },
    },
    {
        "name": "lex_verify_license",
        "description": "Verify Community Seed or commercial license token.",
        "inputSchema": {"type": "object", "properties": {"token": {"type": "string"}}},
    },
    {
        "name": "lex_benchmark",
        "description": "Benchmark Python fallback vs Pure Safe Rust worker.",
        "inputSchema": {"type": "object", "properties": {"iterations": {"type": "integer"}}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "lex_diff_amendments":
        return diff_lex_amendments_raw(args["base_clauses"], args["head_clauses"])
    if name == "lex_audit_citations":
        return audit_bibliographic_citations_raw(
            str(args["text"]),
            allow_domains=list(args.get("allow_domains") or []),
            block_domains=list(args.get("block_domains") or []),
        )
    if name == "lex_validate_doi":
        return validate_doi_raw(str(args["doi"]))
    if name == "lex_verify_isbn":
        return verify_isbn_raw(str(args["isbn"]))
    if name == "lex_verify_issn":
        return verify_issn_raw(str(args["issn"]))
    if name == "lex_audit_bundle":
        return audit_regulatory_bundle(
            base_clauses=args["base_clauses"],
            head_clauses=args["head_clauses"],
            document_text=str(args["document_text"]),
        )
    if name == "lex_verify_license":
        return verify_license_token(args.get("token"))
    if name == "lex_benchmark":
        return benchmark_backends(int(args.get("iterations", 200)))
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload)}],
                    "isError": False,
                },
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": str(exc)},
                }
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()

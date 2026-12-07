"""Fuzz tests for lex-blame-citations."""
from __future__ import annotations

import io

from lex_blame_citations import (
    audit_bibliographic_citations_raw,
    diff_lex_amendments_raw,
    validate_doi_raw,
    verify_isbn_raw,
    verify_issn_raw,
)
from lex_blame_citations.mcp_server import MAX_STDIN_LINE_BYTES, run_stdio_server


def test_fuzz_empty_and_malformed_inputs() -> None:
    assert diff_lex_amendments_raw([], [])["summary"]["total_base"] == 0
    assert audit_bibliographic_citations_raw("")["ok"] is True
    assert validate_doi_raw("")["valid"] is False
    assert verify_isbn_raw("")["valid"] is False
    assert verify_issn_raw("")["valid"] is False


def test_fuzz_mcp_4mib_guard() -> None:
    oversized = "y" * (MAX_STDIN_LINE_BYTES + 10) + "\n"
    stdin = io.StringIO(oversized + "{broken\n")
    stdout = io.StringIO()
    run_stdio_server(stdin, stdout)
    lines = stdout.getvalue().strip().splitlines()
    assert len(lines) == 2
    assert "4 MiB" in lines[0]
    assert "-32700" in lines[1]

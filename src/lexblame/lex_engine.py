"""Composite regulatory amendment & bibliographic citation audit engine."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from .rust_core import audit_bibliographic_citations_raw, diff_lex_amendments_raw


def audit_regulatory_bundle(
    *,
    base_clauses: Sequence[Mapping[str, Any]],
    head_clauses: Sequence[Mapping[str, Any]],
    document_text: str,
    allow_domains: Sequence[str] = (),
    block_domains: Sequence[str] = (),
    backend: str = "auto",
) -> dict[str, Any]:
    """Run clause-level amendment diff and bibliographic citation audit together."""
    amendments = diff_lex_amendments_raw(base_clauses, head_clauses, backend=backend)
    citations = audit_bibliographic_citations_raw(
        document_text,
        allow_domains=allow_domains,
        block_domains=block_domains,
        backend=backend,
    )
    ok = bool(citations["ok"])
    return {
        "ok": ok,
        "verdict": "PASS" if ok else "BLOCK",
        "amendments": amendments,
        "citations": citations,
    }

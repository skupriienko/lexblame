"""Typed data models for lex-blame-citations."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class AmendmentRecord:
    """Clause-level regulatory amendment with modal shift and blame lineage."""

    clause_id: str
    change_type: str
    blame_author: str
    modal_shift: str | None
    severity: str
    threshold_mutations: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class CitationAuditReport:
    """Bibliographic citation, checksum, and domain source-tier audit report."""

    ok: bool
    doi_count: int
    valid_dois: int
    invalid_dois: list[str]
    isbn_count: int
    valid_isbns: int
    invalid_isbns: list[str]
    issn_count: int
    valid_issns: int
    invalid_issns: list[str]
    duplicate_citations: list[str]
    blocked_domains: list[str]
    unlisted_domains: list[str]
    domain_count: int

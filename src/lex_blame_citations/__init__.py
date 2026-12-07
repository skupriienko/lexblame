"""lex-blame-citations: Regulatory amendment differ and bibliographic citation auditor."""
from __future__ import annotations

from .lex_engine import audit_regulatory_bundle
from .license_guard import issue_offline_token, verify_license_token
from .models import AmendmentRecord, CitationAuditReport
from .rust_core import (
    audit_bibliographic_citations_raw,
    benchmark_backends,
    diff_lex_amendments_raw,
    ping_raw,
    using_rust_backend,
    validate_doi_raw,
    verify_isbn_raw,
    verify_issn_raw,
)

__all__ = [
    "AmendmentRecord",
    "CitationAuditReport",
    "audit_bibliographic_citations_raw",
    "audit_regulatory_bundle",
    "benchmark_backends",
    "diff_lex_amendments_raw",
    "issue_offline_token",
    "ping_raw",
    "using_rust_backend",
    "validate_doi_raw",
    "verify_isbn_raw",
    "verify_issn_raw",
    "verify_license_token",
]

__version__ = "1.0.0"

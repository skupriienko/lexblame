"""Deterministic mutation tests for lex-blame-citations."""
from __future__ import annotations

from lex_blame_citations import (
    audit_bibliographic_citations_raw,
    diff_lex_amendments_raw,
    verify_isbn_raw,
    verify_issn_raw,
)


def test_mutation_modal_shift_detected() -> None:
    base = [{"id": "s1", "text": "MAY retain", "author": "a"}]
    same = [{"id": "s1", "text": "MAY retain", "author": "a"}]
    shifted = [{"id": "s1", "text": "MUST NOT retain", "author": "b"}]
    assert diff_lex_amendments_raw(base, same)["summary"]["modal_shift_count"] == 0
    res = diff_lex_amendments_raw(base, shifted)
    assert res["summary"]["modal_shift_count"] == 1
    assert res["amendments"][0]["severity"] == "critical"


def test_mutation_checksum_digit_fails_isbn_issn() -> None:
    assert verify_isbn_raw("978-0-306-40615-7")["valid"] is True
    assert verify_isbn_raw("978-0-306-40615-8")["valid"] is False
    assert verify_issn_raw("0378-5955")["valid"] is True
    assert verify_issn_raw("0378-5956")["valid"] is False


def test_mutation_blocked_domain_fails_audit() -> None:
    clean = "See https://eur-lex.europa.eu/eli"
    bad = "See https://spam.example/fake"
    assert audit_bibliographic_citations_raw(clean, block_domains=["spam.example"])["ok"] is True
    assert audit_bibliographic_citations_raw(bad, block_domains=["spam.example"])["ok"] is False

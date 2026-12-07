"""Unit tests for lex-blame-citations."""
from __future__ import annotations

from lex_blame_citations import (
    audit_bibliographic_citations_raw,
    audit_regulatory_bundle,
    diff_lex_amendments_raw,
    issue_offline_token,
    ping_raw,
    using_rust_backend,
    validate_doi_raw,
    verify_isbn_raw,
    verify_issn_raw,
    verify_license_token,
)


def test_rust_parity_across_all_engines() -> None:
    assert using_rust_backend()
    assert ping_raw(backend="rust")["forbid_unsafe"] is True

    base = [{"id": "art-1", "text": "Controllers MAY retain logs for 30 days.", "author": "alice"}]
    head = [
        {"id": "art-1", "text": "Controllers SHALL retain logs for 14 days.", "author": "bob"},
        {"id": "art-2", "text": "Audits MUST be signed.", "author": "carol"},
    ]
    r_diff = diff_lex_amendments_raw(base, head, backend="rust")
    p_diff = diff_lex_amendments_raw(base, head, backend="python")
    assert r_diff == p_diff
    assert r_diff["summary"]["modal_shift_count"] == 1
    assert r_diff["summary"]["threshold_mutation_count"] == 1
    assert r_diff["summary"]["added"] == 1

    doc = (
        "Reference 10.1000/182 and ISBN 978-0-306-40615-7 and ISSN 0378-5955 "
        "from https://eur-lex.europa.eu/eli and duplicate 10.1000/182."
    )
    r_cit = audit_bibliographic_citations_raw(
        doc,
        allow_domains=["eur-lex.europa.eu"],
        block_domains=["spam.example"],
        backend="rust",
    )
    p_cit = audit_bibliographic_citations_raw(
        doc,
        allow_domains=["eur-lex.europa.eu"],
        block_domains=["spam.example"],
        backend="python",
    )
    assert r_cit == p_cit
    assert r_cit["ok"] is True
    assert r_cit["duplicate_citations"] == ["doi:10.1000/182"]

    assert validate_doi_raw("10.1000/182", backend="rust")["valid"] is True
    assert verify_isbn_raw("0-306-40615-2", backend="rust")["valid"] is True
    assert verify_issn_raw("0378-5955", backend="rust")["valid"] is True


def test_bundle_and_license() -> None:
    bundle = audit_regulatory_bundle(
        base_clauses=[{"id": "c1", "text": "MAY log", "author": "a"}],
        head_clauses=[{"id": "c1", "text": "SHALL log", "author": "b"}],
        document_text="See 10.1000/182",
    )
    assert bundle["ok"] is True
    assert bundle["verdict"] == "PASS"

    tok = issue_offline_token("acme", "org")
    assert verify_license_token(tok)["valid"] is True

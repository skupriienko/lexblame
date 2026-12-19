"""Hypothesis property tests for lexblame."""

from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st

from lexblame import (
    audit_bibliographic_citations_raw,
    diff_lex_amendments_raw,
    validate_doi_raw,
)


@given(
    st.integers(min_value=1000, max_value=99999),
    st.text(alphabet="abcdefghijklmnopqrstuvwxyz0123456789", min_size=1, max_size=12),
)
def test_valid_doi_syntax_always_accepted(reg: int, suffix: str) -> None:
    doi = f"10.{reg}/{suffix}"
    assert validate_doi_raw(doi, backend="python")["valid"] is True


@given(
    st.text(alphabet=st.characters(min_codepoint=32, max_codepoint=126), min_size=0, max_size=120)
)
def test_citation_audit_never_crashes(text: str) -> None:
    res = audit_bibliographic_citations_raw(text, backend="python")
    assert res["valid_dois"] + len(res["invalid_dois"]) == res["doi_count"]


@given(
    st.lists(
        st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=1, max_size=8),
        min_size=0,
        max_size=6,
    )
)
def test_amendment_diff_counts_consistent(ids: list[str]) -> None:
    clauses = [{"id": cid, "text": "MAY pass", "author": "a"} for cid in ids]
    res = diff_lex_amendments_raw(clauses, clauses, backend="python")
    assert res["summary"]["modified"] == 0
    assert res["summary"]["added"] == 0
    assert res["summary"]["removed"] == 0

"""Runnable quickstart example for lexblame."""

from __future__ import annotations

import json

from lexblame import (
    audit_bibliographic_citations_raw,
    diff_lex_amendments_raw,
    validate_doi_raw,
    verify_isbn_raw,
    verify_issn_raw,
)


def main() -> None:
    base_clauses = [
        {"id": "art-4.1", "text": "Operators shall retain audit logs for 90 days."},
        {"id": "art-4.2", "text": "Maximum fine is 50000 EUR."},
    ]
    head_clauses = [
        {"id": "art-4.1", "text": "Operators may retain audit logs for 30 days."},
        {"id": "art-4.2", "text": "Maximum fine is 50000 EUR."},
    ]

    diff = diff_lex_amendments_raw(base_clauses, head_clauses)
    doi_res = validate_doi_raw("10.1000/182")
    isbn_res = verify_isbn_raw("978-0-306-40615-7")
    issn_res = verify_issn_raw("0378-5955")
    cit_res = audit_bibliographic_citations_raw(
        "See DOI 10.1000/182 and https://doi.org/10.1000/182 for details.",
        allow_domains=["doi.org"],
    )

    print("=== Amendment Diff ===")
    print(json.dumps(diff, indent=2))
    print("\n=== Checksum Verifications ===")
    print(json.dumps({"doi": doi_res, "isbn": isbn_res, "issn": issn_res}, indent=2))
    print("\n=== Citation Audit ===")
    print(json.dumps(cit_res, indent=2))


if __name__ == "__main__":
    main()

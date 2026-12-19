"""Rust-first dispatch layer with exact pure-Python fallback parity."""

from __future__ import annotations

import time
from collections.abc import Mapping, Sequence
from typing import Any

from . import fallback
from .worker import call_worker, find_worker_binary


def using_rust_backend() -> bool:
    return find_worker_binary() is not None


def _dispatch(op: str, payload: dict[str, Any], backend: str) -> dict[str, Any] | None:
    if backend == "python":
        return None
    if backend in ("auto", "rust"):
        res = call_worker(op, payload)
        if res is not None:
            return res
        if backend == "rust":
            raise RuntimeError("Rust worker binary 'lex-blame-worker' is unavailable")
        return None
    raise ValueError(f"Unknown backend {backend!r}")


def ping_raw(*, backend: str = "auto") -> dict[str, Any]:
    res = _dispatch("ping", {}, backend)
    return res if res is not None else fallback.ping()


def diff_lex_amendments_raw(
    base_clauses: Sequence[Mapping[str, Any]],
    head_clauses: Sequence[Mapping[str, Any]],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    norm_b = [dict(b) for b in base_clauses]
    norm_h = [dict(h) for h in head_clauses]
    res = _dispatch(
        "diff_lex_amendments", {"base_clauses": norm_b, "head_clauses": norm_h}, backend
    )
    return res if res is not None else fallback.diff_lex_amendments(norm_b, norm_h)


def audit_bibliographic_citations_raw(
    text: str,
    *,
    allow_domains: Sequence[str] = (),
    block_domains: Sequence[str] = (),
    backend: str = "auto",
) -> dict[str, Any]:
    allow = [str(a) for a in allow_domains]
    block = [str(b) for b in block_domains]
    res = _dispatch(
        "audit_bibliographic_citations",
        {"text": text, "allow_domains": allow, "block_domains": block},
        backend,
    )
    return (
        res
        if res is not None
        else fallback.audit_bibliographic_citations(text, allow_domains=allow, block_domains=block)
    )


def validate_doi_raw(doi: str, *, backend: str = "auto") -> dict[str, Any]:
    res = _dispatch("validate_doi", {"doi": doi}, backend)
    return res if res is not None else {"doi": doi, "valid": fallback.is_valid_doi(doi)}


def verify_isbn_raw(isbn: str, *, backend: str = "auto") -> dict[str, Any]:
    res = _dispatch("verify_isbn", {"isbn": isbn}, backend)
    return res if res is not None else {"isbn": isbn, "valid": fallback.is_valid_isbn(isbn)}


def verify_issn_raw(issn: str, *, backend: str = "auto") -> dict[str, Any]:
    res = _dispatch("verify_issn", {"issn": issn}, backend)
    return res if res is not None else {"issn": issn, "valid": fallback.is_valid_issn(issn)}


def benchmark_backends(iterations: int = 200) -> dict[str, Any]:
    iters = max(1, min(int(iterations), 5000))
    base = [{"id": "s1", "text": "Vendors MAY retain 30 days.", "author": "alice"}]
    head = [{"id": "s1", "text": "Vendors SHALL retain 14 days.", "author": "bob"}]
    doc = "See 10.1000/182 ISBN 978-0-306-40615-7 ISSN 0378-5955 https://eur-lex.europa.eu/eli"

    t0 = time.perf_counter()
    for _ in range(iters):
        fallback.diff_lex_amendments(base, head)
        fallback.audit_bibliographic_citations(doc, allow_domains=["eur-lex.europa.eu"])
    py_us = ((time.perf_counter() - t0) / iters) * 1_000_000.0

    rust_avail = using_rust_backend()
    rust_us: float | None = None
    if rust_avail:
        r_iters = min(iters, 100)
        t1 = time.perf_counter()
        for _ in range(r_iters):
            diff_lex_amendments_raw(base, head, backend="rust")
            audit_bibliographic_citations_raw(
                doc, allow_domains=["eur-lex.europa.eu"], backend="rust"
            )
        rust_us = ((time.perf_counter() - t1) / r_iters) * 1_000_000.0

    speedup = round(py_us / rust_us, 2) if (rust_us is not None and rust_us > 0) else None
    return {
        "ok": True,
        "iterations": iters,
        "rust_available": rust_avail,
        "rust_forbid_unsafe": True,
        "backend_active": "rust" if rust_avail else "python",
        "python_us_per_call": round(py_us, 2),
        "rust_us_per_call": round(rust_us, 2) if rust_us is not None else None,
        "speedup": speedup,
    }

"""Pure-Python fallback with exact algorithmic parity to Pure Safe Rust lex_blame_core."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

_MODAL_RANKS: dict[str, int] = {
    "MAY": 1,
    "OPTIONAL": 1,
    "SHOULD": 2,
    "SHALL": 3,
    "MUST": 3,
    "REQUIRED": 3,
    "MAY NOT": 4,
    "SHALL NOT": 4,
    "MUST NOT": 4,
}


def ping() -> dict[str, Any]:
    return {"worker": "python-fallback", "version": "1.0.2", "forbid_unsafe": True}


def _extract_modals(text: str) -> list[str]:
    words: list[str] = []
    buf: list[str] = []
    for ch in text:
        if ch.isascii() and ch.isalnum():
            buf.append(ch.upper())
        elif buf:
            words.append("".join(buf))
            buf.clear()
    if buf:
        words.append("".join(buf))

    found: list[str] = []
    i = 0
    while i < len(words):
        if i + 1 < len(words) and words[i + 1] == "NOT" and words[i] in ("MUST", "SHALL", "MAY"):
            found.append(f"{words[i]} NOT")
            i += 2
            continue
        if words[i] in ("MUST", "SHALL", "SHOULD", "MAY", "REQUIRED", "OPTIONAL"):
            found.append(words[i])
        i += 1
    return found


def _extract_numbers(text: str) -> list[str]:
    nums: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        if text[i].isascii() and text[i].isdigit():
            start = i
            has_dot = False
            while i < n:
                if text[i].isascii() and text[i].isdigit():
                    i += 1
                elif (
                    text[i] == "."
                    and not has_dot
                    and i + 1 < n
                    and text[i + 1].isascii()
                    and text[i + 1].isdigit()
                ):
                    has_dot = True
                    i += 1
                else:
                    break
            nums.append(text[start:i])
            continue
        i += 1
    return nums


def diff_lex_amendments(
    base_clauses: Sequence[Mapping[str, Any]],
    head_clauses: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Diff regulatory/policy clauses tracking modal shifts, numeric mutations, and blame lineage."""
    base_map: dict[str, tuple[str, str]] = {}
    for c in base_clauses:
        cid = str(c.get("id") or "").strip()
        if not cid:
            continue
        base_map[cid] = (str(c.get("text") or ""), str(c.get("author") or "unknown"))

    head_map: dict[str, tuple[str, str]] = {}
    for c in head_clauses:
        cid = str(c.get("id") or "").strip()
        if not cid:
            continue
        head_map[cid] = (str(c.get("text") or ""), str(c.get("author") or "unknown"))

    all_ids = sorted(set(base_map) | set(head_map))
    added = 0
    removed = 0
    modified = 0
    unchanged = 0
    modal_shift_count = 0
    threshold_mutation_count = 0
    amendments: list[dict[str, Any]] = []

    for cid in all_ids:
        b = base_map.get(cid)
        h = head_map.get(cid)
        if b is None and h is not None:
            added += 1
            amendments.append(
                {
                    "clause_id": cid,
                    "change_type": "added",
                    "blame_author": h[1],
                    "modal_shift": None,
                    "severity": "info",
                    "threshold_mutations": [],
                    "head_text": h[0],
                }
            )
        elif b is not None and h is None:
            removed += 1
            amendments.append(
                {
                    "clause_id": cid,
                    "change_type": "removed",
                    "blame_author": b[1],
                    "modal_shift": None,
                    "severity": "moderate",
                    "threshold_mutations": [],
                    "base_text": b[0],
                }
            )
        elif b is not None and h is not None:
            if b[0] == h[0]:
                unchanged += 1
                continue
            modified += 1
            bm = _extract_modals(b[0])
            hm = _extract_modals(h[0])
            modal_shift: str | None = None
            severity = "minor"
            if bm and hm and bm[0] != hm[0]:
                modal_shift_count += 1
                modal_shift = f"{bm[0]} -> {hm[0]}"
                severity = (
                    "critical"
                    if _MODAL_RANKS.get(hm[0], 0) > _MODAL_RANKS.get(bm[0], 0)
                    else "moderate"
                )

            bn = _extract_numbers(b[0])
            hn = _extract_numbers(h[0])
            muts: list[str] = []
            for b_num, h_num in zip(bn, hn):
                if b_num != h_num:
                    threshold_mutation_count += 1
                    muts.append(f"{b_num} -> {h_num}")
                    if severity == "minor":
                        severity = "moderate"

            amendments.append(
                {
                    "clause_id": cid,
                    "change_type": "modified",
                    "blame_author": h[1],
                    "modal_shift": modal_shift,
                    "severity": severity,
                    "threshold_mutations": muts,
                }
            )

    return {
        "summary": {
            "total_base": len(base_map),
            "total_head": len(head_map),
            "added": added,
            "removed": removed,
            "modified": modified,
            "unchanged": unchanged,
            "modal_shift_count": modal_shift_count,
            "threshold_mutation_count": threshold_mutation_count,
        },
        "amendments": amendments,
    }


def is_valid_doi(doi: str) -> bool:
    trimmed = doi.strip()
    core = trimmed[4:].strip() if trimmed.lower().startswith("doi:") else trimmed
    if not core.startswith("10."):
        return False
    rest = core[3:]
    if "/" not in rest:
        return False
    registrant, suffix = rest.split("/", 1)
    return (
        4 <= len(registrant) <= 9
        and registrant.isascii()
        and registrant.isdigit()
        and bool(suffix)
        and not any(ch.isspace() for ch in suffix)
    )


def is_valid_isbn(raw: str) -> bool:
    clean = "".join(ch.upper() for ch in raw if (ch.isascii() and ch.isdigit()) or ch in ("X", "x"))
    if len(clean) == 10:
        total = 0
        for idx, ch in enumerate(clean):
            if ch == "X" and idx == 9:
                val = 10
            elif ch.isdigit():
                val = int(ch)
            else:
                return False
            total += (10 - idx) * val
        return total % 11 == 0
    if len(clean) == 13 and clean.isdigit():
        total = sum(int(ch) * (1 if idx % 2 == 0 else 3) for idx, ch in enumerate(clean))
        return total % 10 == 0
    return False


def is_valid_issn(raw: str) -> bool:
    clean = "".join(ch.upper() for ch in raw if (ch.isascii() and ch.isdigit()) or ch in ("X", "x"))
    if len(clean) != 8:
        return False
    total = 0
    for idx, ch in enumerate(clean):
        if ch == "X" and idx == 7:
            val = 10
        elif ch.isdigit():
            val = int(ch)
        else:
            return False
        total += (8 - idx) * val
    return total % 11 == 0


def _extract_dois(text: str) -> list[str]:
    out: list[str] = []
    n = len(text)
    i = 0
    stop_chars = set("])},;\"'")
    while i + 3 < n:
        if text[i : i + 3] == "10." and (
            i == 0 or not (text[i - 1].isascii() and text[i - 1].isalnum())
        ):
            start = i
            while (
                i < n
                and not (text[i].isascii() and text[i].isspace())
                and text[i] not in stop_chars
            ):
                i += 1
            out.append(text[start:i].rstrip("."))
            continue
        i += 1
    return out


def _extract_prefixed_codes(text: str, prefix_upper: str) -> list[str]:
    out: list[str] = []
    n = len(text)
    plen = len(prefix_upper)
    i = 0
    while i + plen <= n:
        if text[i : i + plen].upper() == prefix_upper:
            j = i + plen
            while j < n and text[j] in (":", " ", "\t", "-"):
                j += 1
            start = j
            while j < n and (
                (text[j].isascii() and text[j].isdigit()) or text[j] in ("-", "X", "x")
            ):
                j += 1
            if j > start:
                out.append(text[start:j].strip("-"))
            i = j
            continue
        i += 1
    return out


def _extract_domains(text: str) -> list[str]:
    out: list[str] = []
    rest = text
    stop_chars = set("/)]>\"',")
    while "http" in rest:
        pos = rest.find("http")
        sub = rest[pos:]
        if sub.startswith("https://"):
            after = sub[8:]
        elif sub.startswith("http://"):
            after = sub[7:]
        else:
            rest = sub[4:]
            continue
        end = len(after)
        for idx, ch in enumerate(after):
            if ch in stop_chars or (ch.isascii() and ch.isspace()):
                end = idx
                break
        host = after[:end].lower()
        if host:
            out.append(host)
        rest = after[end:]
    return out


def audit_bibliographic_citations(
    text: str,
    *,
    allow_domains: Sequence[str] = (),
    block_domains: Sequence[str] = (),
) -> dict[str, Any]:
    """Validate DOIs, ISBN/ISSN checksums, duplicate citations, and domain allow/blocklists."""
    dois = _extract_dois(text)
    isbns = _extract_prefixed_codes(text, "ISBN")
    issns = _extract_prefixed_codes(text, "ISSN")
    domains = _extract_domains(text)

    seen_cites: set[str] = set()
    duplicate_citations: set[str] = set()

    valid_dois = 0
    invalid_dois: list[str] = []
    for d in dois:
        key = f"doi:{d.lower()}"
        if key in seen_cites:
            duplicate_citations.add(key)
        else:
            seen_cites.add(key)
        if is_valid_doi(d):
            valid_dois += 1
        else:
            invalid_dois.append(d)

    valid_isbns = 0
    invalid_isbns: list[str] = []
    for b in isbns:
        key = f"isbn:{b.upper()}"
        if key in seen_cites:
            duplicate_citations.add(key)
        else:
            seen_cites.add(key)
        if is_valid_isbn(b):
            valid_isbns += 1
        else:
            invalid_isbns.append(b)

    valid_issns = 0
    invalid_issns: list[str] = []
    for s in issns:
        key = f"issn:{s.upper()}"
        if key in seen_cites:
            duplicate_citations.add(key)
        else:
            seen_cites.add(key)
        if is_valid_issn(s):
            valid_issns += 1
        else:
            invalid_issns.append(s)

    allow_set = {a.lower() for a in allow_domains}
    block_set = {b.lower() for b in block_domains}
    blocked: set[str] = set()
    unlisted: set[str] = set()
    for dom in domains:
        if dom in block_set:
            blocked.add(dom)
        elif allow_set and dom not in allow_set:
            unlisted.add(dom)

    ok = (
        not invalid_dois
        and not invalid_isbns
        and not invalid_issns
        and not blocked
        and not unlisted
    )
    return {
        "ok": ok,
        "doi_count": len(dois),
        "valid_dois": valid_dois,
        "invalid_dois": invalid_dois,
        "isbn_count": len(isbns),
        "valid_isbns": valid_isbns,
        "invalid_isbns": invalid_isbns,
        "issn_count": len(issns),
        "valid_issns": valid_issns,
        "invalid_issns": invalid_issns,
        "duplicate_citations": sorted(duplicate_citations),
        "blocked_domains": sorted(blocked),
        "unlisted_domains": sorted(unlisted),
        "domain_count": len(domains),
    }

# lexblame

![Version](https://img.shields.io/badge/version-1.0.1-blue.svg) [![CI](https://github.com/skupriienko/lexblame/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/lexblame/actions/workflows/ci.yml) [![Python 3.10+](https://img.shields.io/badge/python-3.10+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/) [![Safe Rust](https://img.shields.io/badge/rust-%23![forbid(unsafe__code)]-DEA584.svg?logo=rust&logoColor=black)](rust/Cargo.toml) [![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-2ea44f.svg)](pyproject.toml) [![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-6f42c1.svg)](https://modelcontextprotocol.io/) [![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

Catch silent regulatory modal shifts (`shall` -> `may`), numeric threshold mutations, and hallucinated DOIs, ISBNs, or ISSNs in legal and research drafts before review.

## The Problem
Line-by-line text diffs bury high-risk obligation changes—turning a mandatory `shall` into an optional `may`, or altering a retention window from `90` to `30` days—inside formatting noise. Meanwhile, LLM-assisted research and compliance drafts routinely fabricate plausible-looking DOIs, ISBNs, ISSNs, or cite unapproved domains. `lexblame` pairs deterministic clause-lineage diffing with offline checksum and domain verification, backed by an optional `#![forbid(unsafe_code)]` Rust stdio worker.

## Installation

```bash
pip install "git+https://github.com/skupriienko/lexblame.git"
```

Optional Pure Safe Rust worker build (falls back to exact-parity pure Python automatically if not built):

```bash
cargo build --release --manifest-path rust/Cargo.toml
```

## Quickstart

See below for `lexblame` details and runnable verification examples.


### CLI

```bash
lexblame validate-doi 10.1000/182
lexblame verify-isbn 978-0-306-40615-7
lexblame verify-issn 0378-5955
lexblame diff-amendments base_clauses.json head_clauses.json
lexblame audit-citations draft.md --allow-domain doi.org
```

Available CLI subcommands: `diff-amendments`, `audit-citations`, `validate-doi`, `verify-isbn`, `verify-issn`, `audit-bundle`, `verify-license`, `benchmark`, `mcp`.

### Python API

```python
from lexblame import (
    audit_bibliographic_citations_raw,
    diff_lex_amendments_raw,
    validate_doi_raw,
    verify_isbn_raw,
    verify_issn_raw,
)

doi_ok = validate_doi_raw("10.1000/182")
isbn_ok = verify_isbn_raw("978-0-306-40615-7")
issn_ok = verify_issn_raw("0378-5955")
```

See [examples/quickstart.py](examples/quickstart.py) for a full runnable walkthrough.

### MCP Server (Stdio JSON-RPC 2.0)

```json
{
  "mcpServers": {
    "lexblame": {
      "command": "lexblame-mcp",
      "args": []
    }
  }
}
```

Exposed MCP tools: `lex_diff_amendments`, `lex_audit_citations`, `lex_validate_doi`, `lex_verify_isbn`, `lex_verify_issn`, `lex_audit_bundle`, `lex_verify_license`, `lex_benchmark`.

## Technical Architecture & Specialist Reference

- **`lexblame/lex_engine.py`**: Composite regulatory amendment and bibliographic citation audit engine (`audit_regulatory_bundle`).
- **`lexblame/rust_core/`**: Rust-first dispatch (`__init__.py`) to `lex-blame-worker --worker` over newline-delimited JSON stdio (`worker.py`), with deterministic pure-Python parity (`fallback.py`).
- **`lexblame/models.py`**: Typed records (`AmendmentRecord`, `CitationAuditReport`) for clause diffs and citation findings.
- **`lexblame/cli.py` & `lexblame/mcp_server.py`**: 9-subcommand CLI and zero-dependency stdio JSON-RPC 2.0 MCP server (`2026-07-28`).
- **`lexblame/license_guard.py`**: Offline/online HMAC-SHA256 commercial license verification.
- **`rust/`**: Zero-dependency `#![forbid(unsafe_code)]` Rust crate (`lex_blame_core` / `lex-blame-worker`).
- See [docs/spec.md](docs/spec.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), and [docs/COMPETITIVE_RESEARCH.md](docs/COMPETITIVE_RESEARCH.md) for the full specification.

## Competitive Comparison Matrix

| Capability | `lexblame` | Line-by-line `git diff` | Online Crossref Lookup |
| :--- | :---: | :---: | :---: |
| Regulatory modal shift (`shall`->`may`) detection | Yes | Buried in noise | No |
| Offline DOI/ISBN/ISSN Mod-11 verification | Yes | No | Requires network |
| Safe Rust worker + 8 MCP tools | Yes | No | No |

## When NOT to Use

- **Live DOI/URL resolution**: `lexblame` validates DOI syntax, ISBN-10/13 and ISSN Mod-11 checksums, and domain allow/blocklists completely offline; it does not query Crossref or check whether a URL returns HTTP 200.
- **Scanned PDFs or OCR**: Input must be extracted text or structured clause JSON; `lexblame` does not perform PDF parsing or OCR.
- **Full semantic legal interpretation**: Clause diffing flags modal shifts and numeric mutations deterministically, not case-law equivalence.

## Development & Verification

```bash
pytest -q
cargo test --manifest-path rust/Cargo.toml -q
python examples/quickstart.py
```

See [SECURITY.md](SECURITY.md) for vulnerability reporting.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Licensed under **Apache-2.0** (see [LICENSE](LICENSE)).

- **Community Seed Tier:** Free for individuals, open-source projects, and organizations with `<200 employees` and `<$10M` annual revenue.
- **Commercial & Enterprise SLA:** Organizations exceeding those thresholds or requiring priority support, custom integrations, or compliance SLAs should review [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md).

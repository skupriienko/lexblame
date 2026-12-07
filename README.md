# Lex-Blame & Citations

Clause-level regulatory amendment differ and deterministic bibliographic citation auditor with a Pure Safe Rust core.

[![CI](https://github.com/skupriienko/lex-blame-citations/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/lex-blame-citations/actions/workflows/ci.yml) [![Python 3.11+](https://img.shields.io/badge/python-3.11+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/) [![Safe Rust](https://img.shields.io/badge/rust-%23![forbid(unsafe__code)]-DEA584.svg?logo=rust&logoColor=black)](rust/Cargo.toml) [![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-2ea44f.svg)](pyproject.toml) [![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-6f42c1.svg)](https://modelcontextprotocol.io/) [![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-ff69b4.svg)](https://skupriienko.github.io/#ai-lab)

## Why It Exists & First-Principles Architecture

Legal, compliance, and research teams routinely miss subtle modal shifts (`shall` -> `may`) or numeric threshold mutations buried inside amended regulations, while LLM-generated drafts frequently hallucinate DOIs, ISBNs, ISSNs, or unverified domains. `lex-blame-citations` provides deterministic, zero-dependency clause lineage diffing and checksum-verified citation auditing backed by an optional Pure Safe Rust (`#![forbid(unsafe_code)]`) worker for high-throughput batch pipelines.

| Module | Responsibility |
| :--- | :--- |
| `lex_engine.py` | Composite regulatory amendment & bibliographic citation audit engine |
| `fallback.py` / `worker.py` | Pure-Python parity engine and line-delimited JSON stdio client for Rust `lex-blame-worker` |
| `models.py` | Typed records (`AmendmentRecord`, `CitationAuditReport`) for clause diffs and citation findings |
| `cli.py` | 9-subcommand CLI (`diff-amendments`, `audit-citations`, `validate-doi`, `verify-isbn`, `verify-issn`, `audit-bundle`, `verify-license`, `benchmark`, `mcp`) |
| `mcp_server.py` | Zero-dependency stdio JSON-RPC 2.0 MCP server (`2026-07-28`) |
| `license_guard.py` | Offline and online HMAC-SHA256 commercial license verification |
| `rust/` | Pure Safe Rust (`#![forbid(unsafe_code)]`) core worker with deterministic Python parity |

## Installation

```bash
pip install "git+https://github.com/skupriienko/lex-blame-citations.git"
```

Optional Pure Safe Rust worker build:

```bash
cargo build --release --manifest-path rust/Cargo.toml
```

## CLI Quickstart

```bash
python -m lex_blame_citations.cli validate-doi 10.1000/182
python -m lex_blame_citations.cli verify-isbn 978-0-306-40615-7
python -m lex_blame_citations.cli diff-amendments base_clauses.json head_clauses.json
python -m lex_blame_citations.cli audit-citations draft.md --allow-domain doi.org
```

## Python API Quickstart

```python
from lex_blame_citations import (
    validate_doi_raw,
    verify_isbn_raw,
    verify_issn_raw,
    diff_lex_amendments_raw,
    audit_bibliographic_citations_raw,
)

doi_ok = validate_doi_raw("10.1000/182")
isbn_ok = verify_isbn_raw("978-0-306-40615-7")
issn_ok = verify_issn_raw("0378-5955")
```

## MCP Server Configuration

`lex-blame-citations` ships a zero-dependency stdio JSON-RPC 2.0 MCP server (`2026-07-28`) exposing: `lex_diff_amendments`, `lex_audit_citations`, `lex_validate_doi`, `lex_verify_isbn`, `lex_verify_issn`, `lex_audit_bundle`, `lex_verify_license`, `lex_benchmark`.

```json
{
  "mcpServers": {
    "lex-blame-citations": {
      "command": "lex-blame-citations-mcp",
      "args": []
    }
  }
}
```

## License

Licensed under **Apache-2.0** (see [LICENSE](LICENSE)).

- **Community Seed Tier:** Free for individuals, open-source projects, and organizations with `<200 employees` and `<$10M` annual revenue.
- **Commercial & Enterprise SLA:** Organizations exceeding those thresholds or requiring priority support, custom integrations, or compliance SLAs should review [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md).

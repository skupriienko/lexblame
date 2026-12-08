# lexblame Specification

## Purpose

`lexblame` catches silent regulatory modal shifts (`shall` -> `may`, `must` -> `should`), numeric threshold mutations, and hallucinated bibliographic identifiers (DOIs, ISBN-10/13, ISSN, and domain allow/blocklists) in legal, compliance, and research drafts.

## Architecture

1. **Composite Audit Engine (`lexblame.lex_engine`)**
   - `audit_regulatory_bundle(...)`: Runs clause-level amendment diffing alongside bibliographic citation auditing.

2. **Rust-First Dispatch (`lexblame.rust_core`)**
   - `worker.py`: Locates `lex-blame-worker` and dispatches newline-delimited JSON requests over stdio (`--worker`).
   - `fallback.py`: Pure-Python implementation with exact parity when the Rust binary is unavailable.
   - Core operations: `diff_lex_amendments_raw`, `audit_bibliographic_citations_raw`, `validate_doi_raw`, `verify_isbn_raw`, `verify_issn_raw`.

3. **Pure Safe Rust Core (`rust/`)**
   - `#![forbid(unsafe_code)]` enforced at crate root (`src/lib.rs` and `src/main.rs`).
   - Zero external crate dependencies.

4. **CLI (`lexblame`) & MCP Server (`lexblame-mcp`)**
   - 9 CLI subcommands: `diff-amendments`, `audit-citations`, `validate-doi`, `verify-isbn`, `verify-issn`, `audit-bundle`, `verify-license`, `benchmark`, `mcp`.
   - Stdio JSON-RPC 2.0 MCP server (`protocolVersion`: `2026-07-28`) with 4 MiB line guard.

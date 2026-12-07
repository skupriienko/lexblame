# lex-blame-citations

Zero-dependency clause-level regulatory/policy amendment differ (modal shifts `MAY -> SHALL -> MUST NOT`, numeric threshold mutations, blame lineage) and deterministic DOI/ISBN/ISSN/domain bibliographic citation auditor.

Built with a Pure Safe Rust worker (`lex-blame-worker`, `#![forbid(unsafe_code)]`, zero external crates), exact pure-Python fallback parity, a 9-command CLI, and an 8-tool MCP server (`protocolVersion 2026-07-28`).

## Features

1. **Regulatory Amendment Differ (`diff_lex_amendments`)**: Tracks clause additions, removals, modifications, deontic modal shifts, numeric threshold mutations, and blame lineage.
2. **Bibliographic Citation Auditor (`audit_bibliographic_citations`)**: Validates DOI syntax, ISBN-10/ISBN-13 Mod-11/Mod-10 checksums, ISSN Mod-11 checksums, duplicate citations, and domain source-tier allow/blocklists.

## CLI Commands (9)

- `lex-blame-citations diff-amendments <base_json> <head_json>`
- `lex-blame-citations audit-citations <input_file> [--allow-domain ...] [--block-domain ...]`
- `lex-blame-citations validate-doi <doi>`
- `lex-blame-citations verify-isbn <isbn>`
- `lex-blame-citations verify-issn <issn>`
- `lex-blame-citations audit-bundle --base-json ... --head-json ... --doc-file ...`
- `lex-blame-citations verify-license [--token ...]`
- `lex-blame-citations benchmark [--iterations 200]`
- `lex-blame-citations mcp`

## MCP Server (8 Tools)

Protocol version `2026-07-28` over stdio JSON-RPC 2.0 with a 4 MiB line guard:
`lex_diff_amendments`, `lex_audit_citations`, `lex_validate_doi`, `lex_verify_isbn`, `lex_verify_issn`, `lex_audit_bundle`, `lex_verify_license`, `lex_benchmark`.

## License

Open-Core Dual-Contour Model: `Apache-2.0` ([LICENSE](LICENSE), [NOTICE](NOTICE)) + Commercial Org (`$129.00/mo`, [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md)).

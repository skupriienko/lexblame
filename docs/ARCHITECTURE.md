# Architecture — `lexblame`

**`lexblame`** (`v1.0.2`, `Apache-2.0`, `requires-python = ">=3.10"`, `dependencies = []`) catches **silent regulatory modal shifts (`shall` → `may`)**, **numeric threshold mutations**, and **hallucinated DOIs / ISBNs / ISSNs** in legal and research drafts before review. It runs on pure Python stdlib with zero runtime dependencies and ships dual CLI aliases (`lexblame`, `lex-blame-citations`) and Stdio MCP servers (`lexblame-mcp`, `lex-blame-citations-mcp`).

## Dual-Plane System Topology

```text
+------------------------------------------------------------------------------+
|                       Client & CI/CD Entrypoints                             |
|   CLI: lexblame | lex-blame-citations (lexblame.cli:main)                    |
|   MCP: lexblame-mcp | lex-blame-citations-mcp (lexblame.mcp_server:main)     |
+--------------------------------------+---------------------------------------+
                                       |
                                       v
+------------------------------------------------------------------------------+
|                  Python Inspection Plane (src/lexblame/)                     |
|   Modal Shift Detector     — catches normative weakening (`shall` -> `may`)  |
|   Threshold Mutation Gate  — flags silent numeric/unit drift across drafts   |
|   Citation Checksum Audit  — validates DOI / ISBN / ISSN syntax & digits     |
|   Zero-Dependency Engine   — pure stdlib, deterministic exit codes           |
+--------------------+----------------------------------+----------------------+
                     |                                  |
                     v                                  v
+------------------------------------+  +--------------------------------------+
|   Before / After Draft Inputs      |  |   Structured Findings & Exit Code    |
|   Markdown / Plain-Text Legal      |  |   Flags modal weakening, threshold   |
|   & Research Drafts                |  |   drift & invalid identifiers        |
+--------------------+---------------+  +------------------+-------------------+
                     |                                     |
                     +------------------+------------------+
                                        v
+------------------------------------------------------------------------------+
|                 Pre-Review Legal & Research Verification Gate                |
|   Zero outbound network calls | Safe for privileged drafts & manuscripts     |
+------------------------------------------------------------------------------+
```

## Core Inspection Planes

### 1. Regulatory Modal Shift Detector (`shall` → `may`)
- Compares draft revisions for normative modal weakening or strengthening (e.g., mandatory `shall`/`must` silently softened to permissive `may`/`should`).
- Protects legal, regulatory, and policy documents where a single word shift alters binding obligations.

### 2. Numeric Threshold Mutation Gate
- Detects silent mutations in numeric limits, percentages, deadlines, or monetary thresholds between baseline and edited drafts.
- Prevents subtle arithmetic drift introduced during manual or LLM-assisted editing.

### 3. Hallucinated Citation Identifier Audit (`DOI` / `ISBN` / `ISSN`)
- Deterministically validates structural syntax and check digits for **DOIs**, **ISBNs** (ISBN-10 / ISBN-13), and **ISSNs** offline.
- Flags malformed or hallucinated identifiers before peer review or publication.

### 4. Dual CLI & Stdio MCP Entrypoints
- CLI aliases: `lexblame` and `lex-blame-citations` (`lexblame.cli:main`).
- MCP aliases: `lexblame-mcp` and `lex-blame-citations-mcp` (`lexblame.mcp_server:main`).
- Ships `py.typed` and `dependencies = []` (`requires-python = ">=3.10"`).

## Key Source Modules & Symbols

| Module / Path | Primary Responsibility | Key Symbols / Contracts |
| :--- | :--- | :--- |
| `src/lexblame/` | Modal shift, threshold & DOI/ISBN/ISSN validator | Pure Python stdlib |
| `src/lexblame/cli.py` | CLI entrypoint | `lexblame.cli:main` (`lexblame`, `lex-blame-citations`) |
| `src/lexblame/mcp_server.py` | Stdio MCP server entrypoint | `lexblame.mcp_server:main` (`lexblame-mcp`, `lex-blame-citations-mcp`) |
| `src/lexblame/py.typed` | PEP 561 typing marker | `mypy` (`python_version = "3.10"`) |
| `tests/` | Unit & property test suites | `pytest -W error`, `hypothesis>=6.100.0` |

## AIAG-VDA FMEA Failure Mode Matrix

| Failure Mode | Potential Effect | Severity | Occurrence | Detection | Mitigation |
| :--- | :--- | :---: | :---: | :---: | :--- |
| Silent `shall` → `may` modal shift | Weakened contractual/regulatory duty | High | Medium | High | Normative modal shift detector |
| Numeric threshold silently altered | Misstated compliance limit or penalty | High | Medium | High | Cross-draft threshold mutation check |
| Hallucinated DOI / ISBN / ISSN | Invalid citation published in draft | High | High | High | Deterministic syntax & check-digit validation |
| False confidence in syntactically valid DOI | Real syntax pointing to wrong paper | Medium | Medium | Medium | Pair offline checksum check with live Crossref/OpenAlex lookup |
| Binary `.docx` fed directly | Unparsed zip bytes | Low | Medium | High | Convert via plain-text/Markdown or `python-redlines` first |
| Warning regressions in tests | Silent Python deprecation break | Low | Low | High | `pytest` with `addopts = "-W error"` |
| Non-deterministic finding order | Noisy CI/PR diffs | Low | Low | High | Deterministic sorting in output |
| Misuse as full legal redline renderer | Missing Track Changes `.docx` output | Low | Low | Medium | Pair with `evolsb/legal-redline-tools` or `Docxodus` |

## Verification & Quality Gates

- **Tests:** `pytest` (`testpaths = ["tests"]`, `python_files = ["test_*.py"]`, `addopts = "-W error"`, `pythonpath = ["src"]`, `hypothesis>=6.100.0`).
- **Static Checks:** `ruff` (`line-length = 100`, `target-version = "py310"`), `mypy` (`python_version = "3.10"`, `warn_return_any = true`).
- **License Files:** `LICENSE`, `NOTICE`, `LICENSE-COMMERCIAL.md` (`Apache-2.0`).

## Operational & Scope Boundaries

- `lexblame` is a **deterministic offline pre-review gate** for modal shifts, numeric threshold mutations, and DOI/ISBN/ISSN identifier validity.
- It does **not** perform live semantic fact-checking against web search (pair with `SAFE` or `MiniCheck`) or generate native Word Track Changes `.docx` redlines (pair with `legal-redline-tools`).

## Appendix: Package Metadata

- **Version:** `1.0.2` (`Development Status :: 4 - Beta`).
- **Python Support:** `3.10`, `3.11`, `3.12`, `3.13` (`dependencies = []`).
- **Homepage:** `https://github.com/skupriienko/lexblame`.
- **Interactive Lab:** `https://skupriienko.github.io/lexblame/`.
- **Issue Tracker:** `https://github.com/skupriienko/lexblame/issues`.
- **CLI Aliases:** `lexblame`, `lex-blame-citations`.
- **MCP Aliases:** `lexblame-mcp`, `lex-blame-citations-mcp`.
- **Build Backend:** `setuptools>=75.0.0`.
- **Typing Marker:** `lexblame = ["py.typed"]`.
- **Privacy Guarantee:** Offline inspection keeps privileged legal/research drafts local.
- **Topic Classification:** `Text Processing :: Linguistic`.
- **Normative Verbs Tracked:** `shall`, `must`, `may`, `should` modal shifts.
- **Citation Identifiers:** DOI, ISBN-10/13, and ISSN checksum validation.
- **CI Integration:** Deterministic exit codes block drafts with silent drift.
- **Agent Integration:** Stdio JSON-RPC 2.0 via `lexblame-mcp`.
- **Maintainer:** Serhii Kupriienko (`@skupriienko`).
- **Documentation Sync:** Keep `README.md` matrix aligned with `docs/COMPETITIVE_RESEARCH.md`.
- **Review Cadence:** Re-check DOI/ISBN/ISSN validation rules on release.
- **License Note:** `Apache-2.0` with `NOTICE` and `LICENSE-COMMERCIAL.md`.

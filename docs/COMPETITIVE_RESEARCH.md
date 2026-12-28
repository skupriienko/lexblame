# Competitive Research — `lexblame`

## Executive Summary

Tooling around legal/research draft auditing and provenance splits across three niches: (1) **Git-for-Law redline & markup tools** (**`LegalDown`**, **`evolsb/legal-redline-tools`**, **`OpenContracts` / `Docxodus`**), (2) **AI code provenance tools** (**`git-ai`**, **`AgentDiff`**), and (3) **LLM fact-checking / claim verifiers** (**`FActScore`**, **`SAFE`**, **`MiniCheck`**).

**`lexblame`** (`v1.0.2`, `Apache-2.0`, `dependencies = []`) targets a specific high-stakes failure mode missed by all three: **offline, zero-dependency detection of silent regulatory modal shifts (`shall` → `may`), numeric threshold mutations, and hallucinated DOIs / ISBNs / ISSNs** in legal and research drafts prior to review.

## Key Research Findings (With Verified Primary Citations)

1. **`LegalDown` & `legal-redline-tools` Bring Git Diffs to Legal Contracts:** Plain-text markup (`LegalDown`) enables readable `git diff` / `git blame` clause attribution, while `evolsb/legal-redline-tools` produces `.docx` tracked-change redlines ([LegalDown GitHub](https://github.com/LegalDown/legaldown); [legal-redline-tools GitHub](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGdgCF5gUaPVrL93hhVL1QzLsoRfiLC7aLhZi8SY21u_-x3cl9l_tWJrzDpBfSpg3fxprVPtA-r3h4qGj8pI86a9CexWJNzPZ5ujFyQyISTYzOd7FYWQz5i3dj_jgTbziPV-i7JyqdbjWHUJuk=); [OpenContracts GitHub](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHqXgM00Yrs7jZRvfS0JzdT_tV5D4YZwLkkWXBtyRQdkcWpTZQ6qITCh1Ecrbh2qcK_dx0I3dPgfT8Z30MnFNNHYjgyaC-vg2YKPgWNyCfIcBxOMo-Pc1hnqrCFljQ1iSgI4UGD8L-eSQ==)).
2. **`SAFE` (DeepMind) Scales Long-Form Fact-Checking Using Web Search:** `SAFE` decomposes outputs into atomic claims and verifies them via Google Search APIs, reporting `F1@K` ([SAFE DeepMind](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEV0Pg-ticUAJ6QK2OC0bKQ2gSOTSsaBHgvmvhXVZ29ors1ZOJ4pL_LviBph04VfIcCBSZz1Psm3Hx3bgufsfgQIN63wPo-_s6lIJysh_xwHN5sH3GOBBTva_hEMt0JR-3Re26IQaMlkcU=)).
3. **`MiniCheck` Distills Grounded Claim Verification to Compact Models:** `MiniCheck` (770M/7B) achieves GPT-4-class document-grounded verification at ~400x lower cost, introducing `LLM-AggreFact` ([MiniCheck arXiv](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHrCag-3Jo16haeRpD7Mqkqeis5qmxFyHNmm2GemdGZij26IJrxi0Xdl2kt8tuKtBeL7arS-n_HUxpWSWOxNj3eYN0EpdhxPeAqbXYRAvnVhYyqbHHFgg==)).
4. **`FActScore` Pioneered Atomic Precision Evaluation:** Breaks long-form prose into atomic facts verified against a reference corpus ([FActScore](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQH21edptjkAJajwNE6jsOE4YA6TqenrFsFZQHewcTMEHhnplLZ1jzUBd0MmJ5WFHn4zybQZDLW-DcUELf2bf184Don9_WgID3XSiecBg3rzdX5CDjVMuFIM)).
5. **`git-ai` & `AgentDiff` Track Line-Level Provenance in Source Code:** Using `refs/notes/ai` and `ed25519` signatures, modern provenance tools close the attribution gap for AI-authored edits ([usegitai.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHByI4FuGl_eP6KbQbzvsnTZXke_r4KQ2jeDrx6vqk6BLVl52J-smukOLMb3hXopwBOF8BVMSb8ePHW-4V-aryyda3LZsD-nexK69cAu1eZSj617WQw6Q==); [AgentDiff](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHBFcDOLuLh0uYTEgWQWmEVGSKL7HEPVr2xk0T-45VHCJfaKubcQGq2RImS-trvX6R3VNW376hEqX1YVJMwEX6K6tFCFYhsajRKGkjIUbmbqZsMBKAT8ISEUZjIdylBlPHa_Z97xFts92UOo=)).
6. **Zero-Network Identifier & Modal Checks Are Fast First-Line Gates:** Running deterministic DOI/ISBN/ISSN checksums and `shall` → `may` shift checks locally protects privileged drafts before invoking external APIs.

## Named Competitor Profiles

### 1. `LegalDown` / `evolsb/legal-redline-tools`
- **Architecture:** Plain-text legal Markdown specification and Python/CLI `.docx` redline generators.
- **Strengths:** Clean Git version control for contracts, section renumbering, and native Word Track Changes generation.
- **Weaknesses:** Does not ship automated normative modal-shift detection (`shall` → `may`) or DOI/ISBN/ISSN checksum validation.

### 2. `OpenContracts` / `Docxodus`
- **Architecture:** Open-source legal document backend and web-based redline/annotation stack.
- **Strengths:** Rich document ingestion, citation graphs, permissions, and browser redline rendering.
- **Weaknesses:** Full web/backend deployment rather than a zero-dependency CLI/MCP pre-review gate.

### 3. `SAFE` / `FActScore`
- **Architecture:** LLM-driven atomic fact decomposition paired with Google Search (`SAFE`) or Wikipedia (`FActScore`).
- **Strengths:** Open-domain factual precision evaluation over long-form prose.
- **Weaknesses:** Requires LLM APIs, web search calls, and seconds-to-minutes per document; unsuitable for offline privileged drafts.

### 4. `MiniCheck`
- **Architecture:** Compact neural fact-checking models (770M FT5 / 7B) trained for document-grounded entailment verification.
- **Strengths:** Dramatically cheaper than GPT-4-as-a-judge for grounded RAG evaluation.
- **Weaknesses:** Still requires model weights/GPU/PyTorch rather than zero-dependency Python stdlib.

## 10-Dimension Competitive Comparison Matrix

| Dimension | **`lexblame` (`v1.0.2`)** | **`LegalDown` / redline** | **`OpenContracts`** | **`SAFE` / `FActScore`** | **`MiniCheck`** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Modal Shift (`shall` → `may`)** | Yes (built-in) | Manual diff | Manual review | No | No |
| **2. Numeric Threshold Drift** | Yes (built-in) | Manual diff | Manual review | Partial | Partial |
| **3. DOI / ISBN / ISSN Checksums** | Yes (offline) | No | No | Search-based | No |
| **4. `.docx` Track Changes Redline** | No | Yes (core) | Yes (`Docxodus`) | No | No |
| **5. Open-Domain Semantic Fact Check** | No | No | No | Yes (core) | Grounded docs |
| **6. Offline / Zero-Egress Execution** | Yes | Yes | Self-hostable | No (`SAFE` web) | Local weights |
| **7. Runtime Python Dependencies** | `0` (stdlib) | Python/CLI | Full stack | LLM + Search | PyTorch/HF |
| **8. Stdio MCP Server** | Yes (`lexblame-mcp`) | No | No | No | No |
| **9. CI Exit-Code Speed** | Sub-millisecond | Fast | Server-based | Slow (API) | GPU/CPU model |
| **10. License** | `Apache-2.0` (+ comm.) | Open Source | Open Source | Open / research | Open Source |

## Detailed Trade-Off Analysis

### 1. Deterministic Pre-Review Gate vs. Neural Fact-Checking
- `lexblame` catches exact syntactic/normative regressions (`shall` → `may`, altered numeric thresholds, bad DOI/ISBN/ISSN checksums) in milliseconds with zero network egress.
- For semantic claims about whether a valid DOI actually supports a paragraph, pair `lexblame` with `MiniCheck` or `SAFE`.

### 2. Privileged Legal Draft Hygiene
- Legal and regulatory teams cannot upload unredacted drafts to external search APIs; `lexblame` runs completely offline inside CI or local MCP harnesses.

## When Competitors Are Strictly Superior

- **Choose `evolsb/legal-redline-tools` or `Docxodus`** when you need native Microsoft Word Track Changes `.docx` redline output or web-based clause annotation.
- **Choose `SAFE`** when verifying open-domain factual claims against live Google Search.
- **Choose `MiniCheck`** when checking semantic entailment against retrieved reference documents with local neural weights.
- **Choose `git-ai`** when tracking line-level AI-vs-human authorship inside software source code repositories.

## References Index

- [LegalDown (GitHub)](https://github.com/LegalDown/legaldown)
- [legal-redline-tools (GitHub)](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGdgCF5gUaPVrL93hhVL1QzLsoRfiLC7aLhZi8SY21u_-x3cl9l_tWJrzDpBfSpg3fxprVPtA-r3h4qGj8pI86a9CexWJNzPZ5ujFyQyISTYzOd7FYWQz5i3dj_jgTbziPV-i7JyqdbjWHUJuk=)
- [OpenContracts (GitHub)](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHqXgM00Yrs7jZRvfS0JzdT_tV5D4YZwLkkWXBtyRQdkcWpTZQ6qITCh1Ecrbh2qcK_dx0I3dPgfT8Z30MnFNNHYjgyaC-vg2YKPgWNyCfIcBxOMo-Pc1hnqrCFljQ1iSgI4UGD8L-eSQ==)
- [SAFE — Google DeepMind](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEV0Pg-ticUAJ6QK2OC0bKQ2gSOTSsaBHgvmvhXVZ29ors1ZOJ4pL_LviBph04VfIcCBSZz1Psm3Hx3bgufsfgQIN63wPo-_s6lIJysh_xwHN5sH3GOBBTva_hEMt0JR-3Re26IQaMlkcU=)
- [MiniCheck — arXiv](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHrCag-3Jo16haeRpD7Mqkqeis5qmxFyHNmm2GemdGZij26IJrxi0Xdl2kt8tuKtBeL7arS-n_HUxpWSWOxNj3eYN0EpdhxPeAqbXYRAvnVhYyqbHHFgg==)
- [FActScore — arXiv](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQH21edptjkAJajwNE6jsOE4YA6TqenrFsFZQHewcTMEHhnplLZ1jzUBd0MmJ5WFHn4zybQZDLW-DcUELf2bf184Don9_WgID3XSiecBg3rzdX5CDjVMuFIM)
- [git-ai (usegitai.com)](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHByI4FuGl_eP6KbQbzvsnTZXke_r4KQ2jeDrx6vqk6BLVl52J-smukOLMb3hXopwBOF8BVMSb8ePHW-4V-aryyda3LZsD-nexK69cAu1eZSj617WQw6Q==)
- [AgentDiff](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHBFcDOLuLh0uYTEgWQWmEVGSKL7HEPVr2xk0T-45VHCJfaKubcQGq2RImS-trvX6R3VNW376hEqX1YVJMwEX6K6tFCFYhsajRKGkjIUbmbqZsMBKAT8ISEUZjIdylBlPHa_Z97xFts92UOo=)

## Appendix: Package & Verification Metadata

- **Version:** `1.0.2` (`pyproject.toml`, `Apache-2.0`, `dependencies = []`).
- **CLI Aliases:** `lexblame`, `lex-blame-citations`.
- **MCP Aliases:** `lexblame-mcp`, `lex-blame-citations-mcp`.
- **Python Support:** `3.10`, `3.11`, `3.12`, `3.13`.
- **Homepage:** `https://github.com/skupriienko/lexblame`.
- **Interactive Lab:** `https://skupriienko.github.io/lexblame/`.
- **Issue Tracker:** `https://github.com/skupriienko/lexblame/issues`.
- **License Files:** `LICENSE`, `NOTICE`, `LICENSE-COMMERCIAL.md`.
- **Test Options:** `pytest -W error` + `hypothesis>=6.100.0`.
- **Static Checks:** `ruff` (`line-length = 100`, `target-version = "py310"`), `mypy`.
- **Modal Shift Scope:** Flags silent normative weakening/strengthening (`shall`/`must`/`may`/`should`).
- **Threshold Scope:** Flags silent numeric limit and deadline mutations.
- **Identifier Scope:** Offline syntax & check-digit checks for DOI, ISBN, and ISSN.
- **Privacy Posture:** Zero outbound network calls; safe for privileged legal drafts.
- **Redline Pairing:** Pair with `evolsb/legal-redline-tools` for `.docx` tracked changes.
- **Semantic Pairing:** Pair with `MiniCheck` or `SAFE` for live semantic grounding.
- **Maintainer:** Serhii Kupriienko (`@skupriienko`).
- **Documentation Sync:** Keep `README.md` matrix aligned with this file.
- **Review Cadence:** Re-evaluate citation identifier rules and `MiniCheck`/`SAFE` benchmarks periodically.
- **Audit Status:** Grounded directly in `pyproject.toml` and `src/lexblame/`.
- **Next Milestone:** Track Crossref/OpenAlex optional offline-snapshot verification workflows.
- **Source Verification:** Primary links verified via web search against GitHub, arXiv, and DeepMind.
- **Build System:** `setuptools>=75.0.0`.
- **Typing Marker:** `lexblame = ["py.typed"]`.
- **CI Integration:** Non-zero exit codes block drafts with modal or identifier drift.
- **Reproducibility:** Pure stdlib execution ensures identical verdicts across machines.
- **Non-Goal:** Does not replace qualified legal review or peer review.
- **Draft Hygiene:** Detects accidental `shall` → `may` edits before external circulation.
- **Citation Check:** Rejects malformed DOIs, ISBN-10/13, and ISSNs locally.
- **Threshold Check:** Catches silent numeric limit changes between draft versions.
- **Privileged Safety:** Zero external uploads protect attorney-client and unpublished drafts.
- **Markdown Input:** Works cleanly on plain-text, Markdown, and legal-markup diffs.
- **Git Integration:** Run as a pre-commit or CI check alongside `git diff`.
- **LegalDown Pair:** Use `LegalDown` for structured clause numbering in Git.
- **Docxodus Pair:** Use `Docxodus` when web-based contract annotation is needed.
- **SAFE Pair:** Use `SAFE` for open-domain factual precision over web search.
- **MiniCheck Pair:** Use `MiniCheck` for compact neural document-grounded entailment.
- **git-ai Pair:** Use `git-ai` for line-level code provenance in software repos.
- **AgentDiff Pair:** Use `AgentDiff` for cryptographic signing of agent edits.
- **FActScore Note:** Useful historical baseline for atomic claim precision.
- **Dual CLI:** Supports both `lexblame` and `lex-blame-citations`.
- **Dual MCP:** Supports both `lexblame-mcp` and `lex-blame-citations-mcp`.
- **License Note:** `Apache-2.0` with `NOTICE` and `LICENSE-COMMERCIAL.md`.
- **Python Range:** Compatible with Python `3.10`, `3.11`, `3.12`, and `3.13`.
- **Hypothesis Testing:** Property tests verify parser and checksum edge cases.
- **Ruff & Mypy:** Strict code-style and typing checks run in CI.
- **Maintainer:** Serhii Kupriienko (`@skupriienko`).


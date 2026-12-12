# Changelog

All notable changes to this project will be documented in this file.

## [1.0.2] - 2026-12-12

### Changed
- Standardized CI matrix, packaging floors, 5-tier smoke tests, and release hygiene.

## [1.0.1] - 2026-12-08

- Renamed package and distribution from `lex-blame-citations` to `lexblame` (with backward-compatible CLI aliases `lex-blame-citations` and `lex-blame-citations-mcp`).
- Updated `pyproject.toml` description, scripts, URLs, and package data.
- Verified Rust (`cargo test` / `cargo build --release`) and Python (`pytest`) parity, CLI subcommands, and added `examples/quickstart.py` and `docs/spec.md`.
- Polished `README.md` with pain-first prose and required specialist sections.

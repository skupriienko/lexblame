"""Integration tests for lexblame CLI, MCP server, and 0-Cyrillic purity."""

from __future__ import annotations

import io
import json
import re
from pathlib import Path

from lexblame.cli import main as cli_main
from lexblame.mcp_server import PROTOCOL_VERSION, TOOLS, run_stdio_server


def test_cli_and_mcp_roundtrip(tmp_path: Path) -> None:
    base_f = tmp_path / "base.json"
    head_f = tmp_path / "head.json"
    doc_f = tmp_path / "doc.md"

    base_f.write_text(
        json.dumps([{"id": "s1", "text": "MAY log 30 days", "author": "a"}]), encoding="utf-8"
    )
    head_f.write_text(
        json.dumps([{"id": "s1", "text": "SHALL log 14 days", "author": "b"}]), encoding="utf-8"
    )
    doc_f.write_text(
        "See 10.1000/182 and ISBN 978-0-306-40615-7 and ISSN 0378-5955.", encoding="utf-8"
    )

    assert cli_main(["diff-amendments", str(base_f), str(head_f)]) == 0
    assert cli_main(["audit-citations", str(doc_f)]) == 0
    assert cli_main(["validate-doi", "10.1000/182"]) == 0
    assert cli_main(["verify-isbn", "978-0-306-40615-7"]) == 0
    assert cli_main(["verify-issn", "0378-5955"]) == 0
    assert (
        cli_main(
            [
                "audit-bundle",
                "--base-json",
                str(base_f),
                "--head-json",
                str(head_f),
                "--doc-file",
                str(doc_f),
            ]
        )
        == 0
    )
    assert cli_main(["verify-license"]) == 0
    assert cli_main(["benchmark", "--iterations", "10"]) == 0

    reqs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "lex_verify_license", "arguments": {}},
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in reqs) + "\n")
    stdout = io.StringIO()
    run_stdio_server(stdin, stdout)
    resps = [json.loads(line) for line in stdout.getvalue().strip().splitlines()]
    assert len(resps) == 3
    assert resps[0]["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert len(resps[1]["result"]["tools"]) == len(TOOLS) == 8
    assert resps[2]["result"]["isError"] is False


def test_zero_cyrillic_and_no_forbidden_substring_in_repo() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    cyrillic = re.compile(r"[\u0400-\u04FF]")
    for p in repo_root.rglob("*"):
        if not p.is_file() or ".git" in p.parts or "target" in p.parts or "__pycache__" in p.parts:
            continue
        if p.suffix in {".py", ".rs", ".md", ".toml"}:
            text = p.read_text(encoding="utf-8")
            assert not cyrillic.search(text), f"Cyrillic found in {p}"
            if p.suffix == ".py":
                assert ("shell" + "=") not in text, f"Forbidden substring found in {p}"

import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]


def run_script(name, *args):
    return subprocess.run([sys.executable, ROOT / "scripts" / name, *args], cwd=ROOT,
                          text=True, capture_output=True)


@pytest.mark.parametrize("status,code,required,evidence,ok", [
    ("passed", 0, "LIVE-001", ["node"], True),
    ("skipped", 0, "LIVE-001", ["node"], False),
    ("failed", 0, "LIVE-001", ["node"], False),
    ("passed", 0, "LIVE-002", ["node"], False),
    ("passed", 1, "LIVE-001", ["node"], False),
    ("passed", 0, "LIVE-001", [], False),
])
def test_gate(tmp_path, status, code, required, evidence, ok):
    source = tmp_path / "results.json"
    source.write_text(json.dumps({"scope": "run", "exit_code": code, "results": [
        {"case_id": "LIVE-001", "title": "demo", "actual": "observed", "status": status, "evidence": evidence}
    ]}))
    result = run_script("check_gate.py", source, required)
    assert (result.returncode == 0) == ok, result.stderr


def test_case_trace_and_safe_text(tmp_path):
    xl = pytest.importorskip("openpyxl")
    data = json.loads((ROOT / "qa/examples/catalog-cases.json").read_text())
    data["cases"][0].update(owner="QA", estimate="5m", title="=1+2")
    source = tmp_path / "input.json"
    source.write_text(json.dumps(data))
    for script, name in [("export_cases.py", "cases.xlsx"), ("export_handoff.py", "handoff.xlsx")]:
        result = run_script(script, source, tmp_path / name)
        assert result.returncode == 0, result.stderr
    sheet = xl.load_workbook(tmp_path / "cases.xlsx")["Readable View"]
    row = dict(zip([cell.value for cell in sheet[2]], [cell.value for cell in sheet[3]], strict=True))
    assert (row["Owner"], row["Estimate"], row["State"]) == ("QA", "5m", "Not Started")
    book = xl.load_workbook(tmp_path / "handoff.xlsx")
    assert len(book.sheetnames) == 7
    assert book["Automation Backlog"]["C2"].data_type == "s"
    assert book["Automation Backlog"]["O2"].value == "待評估"
    assert list(book["Source Mapping"].values)[1:] == [
        (c["source"], c["id"], "AUTO-" + c["id"], "待審", c.get("notes") or None) for c in data["cases"]
    ]

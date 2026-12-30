"""Require an explicit, fully evidenced set of mandatory cases."""
import argparse
import json
from pathlib import Path

from build_report import validate_results


def check_gate(data, required):
    validate_results(data)
    if data.get("exit_code") != 0:
        raise ValueError("Runner did not finish successfully")
    if not required:
        raise ValueError("Empty gate")
    rows = {row["case_id"]: row["status"] for row in data["results"]}
    missing = set(required) - rows.keys()
    unsuccessful = {key for key, status in rows.items() if status != "passed"}
    if missing or unsuccessful:
        raise ValueError(f"Missing: {sorted(missing)}, unsuccessful: {sorted(unsuccessful)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("required", nargs="+")
    args = parser.parse_args()
    check_gate(json.loads(args.results.read_text(encoding="utf-8")), args.required)
    print("Required cases passed")

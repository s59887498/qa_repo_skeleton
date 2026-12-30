"""Generate a review backlog without inferring readiness, credentials or selectors."""
import argparse
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from export_cases import load_cases

HEADERS = {
    "README_使用說明": "工作表|用途",
    "Automation Backlog": "Automation ID|Source Test Case ID|Title|Module|Priority|Layer|Framework|Route|Role|Data ID|Setup|Core Steps|Assertions|Cleanup|Status|Owner|Blocker",
    "Selector Contract": "Screen|Element|Preferred Selector|Fallback|Accessible Name|Required State|Automation ID|Owner|Status",
    "Test Data & Env": "Data ID|Purpose|Environment|Role|Setup|Reset|Env Var Names|Secret Handling|Destructive?|Owner",
    "Execution Matrix": "Suite|Trigger|Frequency|Browsers|Viewport|Tags|Estimated Runtime|Required Env|Artifacts|Triage Owner|Gate?",
    "Source Mapping": "Source|Case ID|Automation ID|Decision|Notes",
    "Glossary": "Term|Definition",
}


def export_handoff(source, destination):
    cases = load_cases(source)
    book = Workbook()
    book.remove(book.active)
    for name, columns in HEADERS.items():
        book.create_sheet(name).append(columns.split("|"))
    for name, purpose in zip(list(HEADERS)[1:], [
        "先 Review 再分派，初始待評估", "UI 定位與狀態須經介面核對",
        "只填環境變數名稱，禁止填值", "分開部署後與夜間回歸",
        "核對案例、來源版本與決議", "補團隊共同用語",
    ], strict=True):
        book.worksheets[0].append([name, purpose])
    for case in cases:
        uid = "AUTO-" + case["id"]
        book["Automation Backlog"].append([
            uid, case["id"], case["title"], case["module"], case["priority"],
            None, None, None, None, None, case["preconditions"],
            "\n".join(step["action"] for step in case["steps"]),
            "\n".join(step["expected"] for step in case["steps"]),
            case["cleanup"], "待評估", case.get("owner"), None,
        ])
        book["Source Mapping"].append([case["source"], case["id"], uid, "待審", case.get("notes")])
    book["Glossary"].append(["待評估", "尚未確認可自動化，未執行"])
    for sheet in book:
        sheet.freeze_panes = "B2"
        sheet.auto_filter.ref = sheet.dimensions
        for col in range(1, sheet.max_column + 1):
            sheet.column_dimensions[get_column_letter(col)].width = 36
        for row in sheet:
            for cell in row:
                if isinstance(cell.value, str):
                    cell.data_type = "s"
                cell.alignment = Alignment(wrap_text=True, vertical="top")
                if cell.row == 1:
                    cell.font = Font(bold=True, color="FFFFFF")
                    cell.fill = PatternFill("solid", fgColor="17465A")
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    book.save(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("destination")
    args = parser.parse_args()
    export_handoff(args.source, args.destination)

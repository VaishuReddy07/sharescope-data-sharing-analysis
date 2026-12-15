"""The Excel formulas must give the same answers as the Python model."""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from openpyxl import load_workbook

from sharescope.cli import run

ROOT = Path(__file__).resolve().parents[1]
RECALC = Path("/mnt/skills/public/xlsx/scripts/recalc.py")


def _recalculate(path: Path) -> bool:
    """Recalculate with LibreOffice when it is available; return False if not."""
    if shutil.which("soffice") is None and shutil.which("libreoffice") is None:
        return False
    if RECALC.exists():
        subprocess.run([sys.executable, str(RECALC), str(path)], check=True, capture_output=True)
        return True
    subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir",
                    str(path.parent / "recalc"), str(path)], check=True, capture_output=True)
    shutil.move(path.parent / "recalc" / path.name, path)
    return True


def test_workbook_matches_python(tmp_path):
    analysis = run(ROOT / "data", tmp_path)
    xlsx = tmp_path / "ShareScope_Decision_Matrix.xlsx"
    wb = load_workbook(xlsx)
    assert wb.sheetnames == ["README", "Criteria", "Methods", "Needs", "Decision Matrix", "Vendor Benchmark"]
    if not _recalculate(xlsx):
        pytest.skip("LibreOffice not installed; formula values not checked")
    values = load_workbook(xlsx, data_only=True)
    methods = values["Methods"]
    excel_scores = {methods.cell(r, 1).value: methods.cell(r, 8).value for r in range(4, 9)}
    for r in analysis["ranking"]:
        assert excel_scores[r["method_id"]] == pytest.approx(r["weighted_score"], abs=1e-3)
    dm = values["Decision Matrix"]
    for i, rec in enumerate(analysis["recommendations"], start=2):
        assert dm.cell(i, 8).value == rec["recommended_method"]
        assert dm.cell(i, 9).value == pytest.approx(rec["fit_score"], abs=1e-3)

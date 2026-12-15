"""Command line entry point: python -m sharescope.cli --data data --out outputs"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .scoring import CRITERIA, decision_matrix, load_inputs, overall_ranking, recommendations
from .workbook import build_workbook


def run(data_dir: str | Path, out_dir: str | Path) -> dict:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    inputs = load_inputs(data_dir)
    ranking = overall_ranking(inputs)
    matrix = decision_matrix(inputs)
    recs = recommendations(inputs)

    ranking.to_csv(out / "method_ranking.csv", index=False)
    matrix.to_csv(out / "decision_matrix.csv", index=False)
    recs.to_csv(out / "recommendations.csv", index=False)
    build_workbook(inputs, out / "ShareScope_Decision_Matrix.xlsx")

    analysis = {
        "criteria": inputs.criteria.to_dict(orient="records"),
        "criteria_ids": CRITERIA,
        "methods": inputs.methods.to_dict(orient="records"),
        "ranking": ranking.to_dict(orient="records"),
        "recommendations": recs.to_dict(orient="records"),
        "matrix": matrix.to_dict(orient="records"),
        "vendors": inputs.vendors.to_dict(orient="records"),
    }
    (out / "analysis.json").write_text(json.dumps(analysis, indent=2), encoding="utf-8")
    return analysis


def main() -> None:
    parser = argparse.ArgumentParser(description="Score data sharing methods and build outputs.")
    parser.add_argument("--data", default="data", help="folder with the input CSV files")
    parser.add_argument("--out", default="outputs", help="folder for generated files")
    args = parser.parse_args()
    analysis = run(args.data, args.out)
    for r in analysis["ranking"]:
        print(f"{r['rank']}. {r['method']:<40} {r['weighted_score']:.2f}")
    print()
    for r in analysis["recommendations"]:
        print(f"{r['customer_need']:<50} -> {r['recommended_method']} ({r['fit_score']:.2f})")


if __name__ == "__main__":
    main()

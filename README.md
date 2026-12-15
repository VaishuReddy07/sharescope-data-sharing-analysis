# ShareScope - Market & Competitive Analysis of Cloud Data Sharing Methods

ShareScope compares five ways to share data with customers and partners, benchmarks how Snowflake,
Databricks, AWS and Google Cloud package their sharing and clean room offers, and turns the result
into a decision matrix and a 10-slide recommendation deck.

| Method | Example products |
|---|---|
| Cloud connectors | Fivetran, Airbyte, JDBC/ODBC, REST APIs |
| Snowflake Secure Data Sharing | Shares, private listings, Cross-Cloud Auto-Fulfillment |
| Databricks Delta Sharing | Databricks-to-Databricks and open sharing |
| Data clean rooms | Snowflake DCR, Databricks Clean Rooms, AWS Clean Rooms, BigQuery DCR |
| Bucket-to-bucket file sharing | S3 cross-account, GCS, Azure Blob |

Each method is scored 1-5 (5 = better) on **security, latency, cost, cross-cloud reach and setup effort**.

## Results

| Customer need | Recommended method | Fit (of 5) |
|---|---|---|
| Live access - recipient on the same platform | Snowflake Secure Data Sharing | 4.75 |
| Live access - recipient on another cloud or tool | Databricks Delta Sharing | 4.30 |
| Privacy-safe joins on customer data | Data clean rooms | 3.65 |
| Bulk or periodic delivery | Databricks Delta Sharing | 4.20 |

Overall ranking with the global weights: Snowflake Sharing 4.50, Delta Sharing 4.15,
connectors 3.15, clean rooms 3.05, bucket files 2.80.

## Outputs (`outputs/`)

| File | What it is |
|---|---|
| `ShareScope_Decision_Matrix.xlsx` | Live Excel model: edit weights or scores and every score, rank and recommendation recalculates |
| `ShareScope_Recommendation_Deck.pptx` | 10-slide deck for decision-makers |
| `method_ranking.csv`, `decision_matrix.csv`, `recommendations.csv` | Flat results |
| `analysis.json` | Everything the deck is built from |

## Project layout

```
data/            criteria.csv, methods.csv, needs.csv, vendors.csv  (the only inputs)
src/sharescope/  scoring.py (validation + scoring), workbook.py (Excel), cli.py
deck/            build_deck.js (pptxgenjs), apply_theme.js
tests/           unit tests + Excel-vs-Python consistency test
```

## Run it

Requirements: Python 3.10+, Node 18+. LibreOffice is optional (used only by the test that
recalculates the workbook and checks Excel matches Python).

```bash
make install   # pip install -e ".[dev]" and npm install
make test      # 9 tests
make deck      # scores -> outputs/*.csv, .xlsx, analysis.json -> .pptx
```

Without make:

```bash
pip install -e ".[dev]" && npm install
python -m sharescope.cli --data data --out outputs
node deck/build_deck.js
```

## How scoring works

* `overall score = sum(criterion score x global weight)` (weights in `criteria.csv`, sum to 1).
* Each customer need has its own weights and a **required capability** (`live_access`,
  `privacy_safe_join`, `bulk_delivery`). A method without that capability scores 0 for the need.
* The recommended method is the highest fit score; the Excel sheet uses the same formulas
  (`SUMPRODUCT`, `INDEX/MATCH`) and a test checks both give the same answer.
* Inputs are validated on load: weights must sum to 1, scores must be 1-5, flags 0/1.

## Sources

Scores are analyst judgements based on vendor documentation (checked December 2026):
Snowflake Data Clean Rooms and auto-fulfillment docs, Databricks Delta Sharing and Clean Rooms docs,
AWS Clean Rooms pricing, Google BigQuery data clean rooms docs. Links are in `data/vendors.csv`
and on the workbook's Vendor Benchmark sheet. Re-check pricing pages before quoting numbers.

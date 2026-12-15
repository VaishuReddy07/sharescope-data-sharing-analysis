# ShareScope

A comparison of the main ways companies share data with customers and partners, and which one to pick for which situation.

I started this because "how should we share this data?" usually gets answered with whatever the team already uses. I wanted a more honest answer, so I compared five methods side by side:

- cloud connectors (Fivetran, Airbyte, JDBC/ODBC, REST APIs)
- Snowflake Secure Data Sharing
- Databricks Delta Sharing
- data clean rooms (Snowflake, Databricks, AWS and Google Cloud all have one now)
- plain bucket-to-bucket file sharing (S3, GCS, Azure Blob)

Each one gets a score from 1 to 5 on security, latency, cost, cross-cloud reach and setup effort. A 5 is always the good end, so for cost it means cheap and for setup it means easy. I also read through how Snowflake, Databricks, AWS and Google Cloud package their sharing and clean room products, since that changes what you actually pay and who can receive the data.

## What I found

There isn't one winner. It depends on what the customer needs:

- If the customer is on the same platform and wants live data, Snowflake Secure Data Sharing fits best (4.75 out of 5).
- If the customer is on another cloud or uses other tools, Delta Sharing comes out ahead (4.30) because it's an open protocol.
- If two companies want to compare customer lists without handing over personal data, a clean room is the only real option (3.65).
- For large monthly or one-off deliveries, Delta Sharing again (4.20), with connectors and files close behind.

On overall score, Snowflake Sharing came first (4.50) and Delta Sharing second (4.15). Bucket files came last (2.80), mostly because the data leaves your control once it's copied.

These scores are my own judgement based on the vendors' documentation (checked in December 2026), so treat them as a starting point. The Excel file lets you change any weight or score and see how the answer moves.

## What's in the repo

```
data/            the inputs: criteria and weights, method scores, customer needs, vendor notes
src/sharescope/  scoring and input checks (scoring.py), the Excel builder (workbook.py), the CLI (cli.py)
deck/            the script that builds the slide deck
tests/           unit tests, plus a check that Excel and Python give the same answers
outputs/         the finished Excel matrix, the 10-slide deck and the CSV results
```

The two files most people will want are `outputs/ShareScope_Decision_Matrix.xlsx` and `outputs/ShareScope_Recommendation_Deck.pptx`.

## Running it

You need Python 3.10 or newer and Node 18 or newer. LibreOffice is optional; one test uses it to recalculate the workbook.

```bash
make install   # installs the Python package and pptxgenjs
make test
make deck      # rebuilds the CSVs, the Excel file and the deck
```

Without make:

```bash
pip install -e ".[dev]"
npm install
python -m sharescope.cli --data data --out outputs
node deck/build_deck.js
```

## How the scoring works

The overall score is each criterion's score times its weight, added up. The weights are in `data/criteria.csv` and have to add up to 1.

Each customer need has its own weights and one capability it can't do without (live access, privacy-safe joins or bulk delivery). A method that doesn't have that capability gets 0 for that need. The recommendation is simply the highest score that's left.

The Excel sheet uses the same logic with normal formulas (SUMPRODUCT, INDEX/MATCH), and a test makes sure both give the same results. If the input files have a mistake, like weights that don't add up or a score of 7, the script stops and says what's wrong instead of producing a wrong answer.

## Sources

Snowflake Data Clean Rooms and auto-fulfilment docs, Databricks Delta Sharing and Clean Rooms docs, the AWS Clean Rooms pricing page and Google's BigQuery data clean rooms docs. The links are in `data/vendors.csv` and on the Vendor Benchmark sheet. Prices change, so check them again before quoting anyone.

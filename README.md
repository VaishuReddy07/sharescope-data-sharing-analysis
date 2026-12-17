# ShareScope

This project compares the main ways a company can share data with its customers and partners, and tries to answer which one to use when.

I started it because that choice usually comes down to whatever tool the team already has. So I took five options and compared them properly: cloud connectors (Fivetran, Airbyte, JDBC or plain APIs), Snowflake Secure Data Sharing, Databricks Delta Sharing, data clean rooms, and plain file sharing between storage buckets on S3, GCS or Azure.

Each one got a score from 1 to 5 on security, how fresh the data is, cost, whether it works across clouds, and how much work it is to set up. A higher score is always better, so a 5 on cost means cheap and a 5 on setup means easy. I also went through how Snowflake, Databricks, AWS and Google Cloud package their sharing and clean room products, because that decides what you actually pay and who can receive the data.

## What I found

There's no single best method. It depends on what the customer needs.

If the customer is on the same platform and wants live data, Snowflake Secure Data Sharing fits best (4.75 out of 5). If they're on another cloud or use different tools, Delta Sharing wins (4.30) because it's an open protocol that almost anything can read. If two companies want to compare customer lists without handing over personal data, a clean room is really the only option (3.65). For big monthly or one-off deliveries, Delta Sharing comes out ahead again (4.20), with connectors and files not far behind.

Overall, Snowflake Sharing scored highest (4.50) and Delta Sharing came second (4.15). File sharing came last (2.80), mainly because once the files are copied you've lost control of the data.

The scores are my own judgement from reading the vendors' documentation in December 2026, so they're a starting point rather than a final answer. In the Excel file you can change any weight or score and see how the recommendation changes.

## What's in here

The inputs are four small CSV files in `data/`: the criteria and their weights, the scores for each method, the customer needs, and my notes on each vendor. The Python code in `src/sharescope/` checks those files, does the scoring and builds the Excel workbook. `deck/` has the script that makes the slides, and `tests/` makes sure the Excel formulas and the Python code give the same answers.

The finished files are in `outputs/`. Most people will only want two of them: `ShareScope_Decision_Matrix.xlsx` and the 10-slide `ShareScope_Recommendation_Deck.pptx`.

## Running it

You need Python 3.10 or newer and Node 18 or newer. LibreOffice is optional. If it's installed, the build uses it to save the formula results inside the workbook, and one test uses it to check them.

```bash
make install
make test
make deck
```

`make deck` rebuilds the CSV results, the Excel file and the slides. If you don't have make:

```bash
pip install -e ".[dev]"
npm install
python -m sharescope.cli --data data --out outputs
node deck/build_deck.js
```

## How the scoring works

The overall score is each criterion's score multiplied by its weight, all added up. The weights are in `data/criteria.csv` and have to add up to 1.

Each customer need has its own weights, plus one thing it can't do without: live access, joining data privately, or bulk delivery. If a method can't do that thing, it gets 0 for that need. The recommendation is just whichever method scores highest after that.

The Excel sheet does the same thing with normal formulas, and one of the tests checks that both give the same results. If an input file has a mistake, like weights that don't add up to 1 or a score of 7, the script stops and tells you instead of quietly giving a wrong answer.

## Sources

I used the Snowflake docs on Data Clean Rooms and auto-fulfilment, the Databricks docs on Delta Sharing and Clean Rooms, the AWS Clean Rooms pricing page and the Google BigQuery data clean rooms docs. The links are in `data/vendors.csv` and on the Vendor Benchmark sheet of the workbook. Prices change often, so check them again before quoting them to anyone.

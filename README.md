# Market Reconcile

**Both CSV files add up to 7,000. Five tickets still need review.**

A small Python tool for comparing gate charges with receipts at the end of a shift. It groups by ticket ID, preserves duplicate rows and shows which records need a second look. All sample records are fictional.

[Try the interactive notebook in Colab](https://colab.research.google.com/github/aboahmed2650/market-reconcile/blob/main/demo.ipynb) · [View saved outputs](demo.ipynb) · [Read the Python source](reconcile.py) · [Inspect the tests](test_reconcile.py)

## What the totals hide

| Ticket | Expected | Paid | Finding |
| --- | ---: | ---: | --- |
| A101 | 1,000 | 1,000 | Match |
| A102 | 3,000 | 2,500 | Amount mismatch |
| A103 | 500 | — | Missing receipt |
| A104 | 0 | 0 | Match, explicitly exempt |
| A105 | 1,500 | 1,500 + 1,500 | Duplicate ID |
| A106 | 1,000 | — | Missing receipt |
| A107 | — | 500 | Receipt only |

The **paired gap** is 500. Only tickets with exactly one row on each side enter that calculation. Unmatched and duplicate records stay visible for review. A gap is not proof of lost money.

## Run locally

Python 3.10+ with the standard library. Tested on Python 3.12.

```sh
git clone https://github.com/aboahmed2650/market-reconcile.git
cd market-reconcile
python -m unittest -v
python reconcile.py crossings.csv receipts.csv
```

```text
7 tickets | 2 matched | 5 for review
Paired gap (expected minus paid): 500
```

For structured output, run `python reconcile.py crossings.csv receipts.csv --json`. The sample deliberately exits with code **1** because records need review. Exit code **0** means no exceptions and **2** means input or usage error.

## Input contract

- Use UTF-8 CSVs with the exact headers in [crossings.csv](crossings.csv) and [receipts.csv](receipts.csv). The program only reads the files.
- Both files need the same ticket identifier. IDs are case-sensitive strings, so `001` and `1` are distinct. Outer whitespace is trimmed.
- Use non-negative whole units of the same currency, up to 15 digits. A zero amount is different from a missing row.
- Duplicate IDs take priority over other findings. Split payments, refunds and currency conversion are outside the scope of this example.
- The tool holds both files in memory and sorts the distinct IDs for deterministic output. Keep real records local.

## Project context

[GateVision](https://github.com/aboahmed2650/GateVision) explores how to estimate expected fees from vehicle images. This independent example starts with two prepared ledgers and assumes a shared ticket ID. It does not read camera feeds or connect to an accounting system.

Developed with OpenAI Codex assistance using synthetic examples. No private market records or application source files are included.

# Continuous Double Auction (CDA) Matching Engine & Zero-Intelligence Market Simulator 2026-
[![Python Version](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A local-first Python order-stream validator built as the intake stage for a Continuous Double Auction (CDA) matching engine. Right now the repository focuses strictly on ingesting, validating, deduplicating, sorting, and summarizing 6-column CSV order files without cloud dependencies, external frameworks, or a matching loop yet.

## Table of Contents

- [About](#about)
- [Why](#why)
- [Current Scope and Out of Scope](#current-scope-and-out-of-scope)
- [Repository Structure](#repository-structure)
- [What the Code Does Right Now](#what-the-code-does-right-now)
- [Validation Rules and Rejection Format](#validation-rules-and-rejection-format)
- [Statistics and Summary Calculations](#statistics-and-summary-calculations)
- [Output Artifacts](#output-artifacts)
- [Running Locally](#running-locally)
- [Smoke Testing and Edge Cases](#smoke-testing-and-edge-cases)
- [Known Limitations and Next Steps](#known-limitations-and-next-steps)

## About

`cda-engine` starts at the data-hygiene boundary of a market microstructure pipeline. Before any two-sided limit order book or discrete-event matching engine consumes a raw CSV stream, malformed rows, duplicate order IDs, non-positive timestamps, invalid sides or order types, and contradictory price/type combinations need to be caught and recorded deterministically.

At this stage, the repository is intentionally minimal: it contains `src/validator.py` and a sample/smoke dataset at `data/raw_order.csv`, alongside standard repository files (`.gitignore`, `LICENSE`, `README.md`). Everything relies solely on the Python standard library (`csv`, `sys`, `decimal`), making runs easy to reproduce offline in Windows PowerShell or any local terminal.

## Why

Matching-engine defects very often begin upstream as dirty or ambiguous inputs:

- A row with too few or too many columns can shift fields or crash a parser.
- Duplicate `order_id` values can silently overwrite state or double-count liquidity.
- `MARKET` orders carrying a numeric price or `LIMIT` orders with zero, negative, or non-finite prices violate basic order semantics.
- Binary floating-point arithmetic can introduce subtle rounding drift when inspecting prices and averages.

Building the validator first makes these assumptions explicit in code, creates an auditable rejection trail (`rejected_orders.log`), and provides a reliable local workflow when cloud environments (such as Codespaces) are unavailable or rate-limited.

## Current Scope and Out of Scope

| Area | Status | Notes |
| :--- | :--- | :--- |
| **CSV ingestion & schema checks** | In scope | Enforces 6 columns, header detection, and I/O error handling |
| **Duplicate `order_id` filtering** | In scope | Tracks seen IDs across the file and logs collisions |
| **Timestamp sorting & summary stats** | In scope | Sorts valid orders ascending; computes volumes and `LIMIT` stats |
| **Rejection logging & reporting** | In scope | Writes `clean_orders.csv`, `rejected_orders.log`, and `validation_summary.txt` |
| **Two-sided order book & matching** | Out of scope (for now) | No FIFO book, best bid/ask tracking, partial fills, or trade tape yet |
| **Order lifecycle mutations** | Out of scope (for now) | No cancels, amends/replaces, expirations, or TIF flags (`IOC`, `FOK`, post-only) |
| **Agent-based / ZI simulation** | Out of scope (for now) | No Zero-Intelligence traders, private valuations, or surplus/efficiency metrics yet |
| **Networking & production infra** | Out of scope | No FIX/ITCH parsers, lock-free queues, colocation, or cloud services |

## Repository Structure

```text
cda-engine/
├── data/
│   └── raw_order.csv
├── src/
│   └── validator.py
├── .gitignore
├── LICENSE
└── README.md
```

## What the Code Does Right Now

The entry point `data_cleaner(filepath="data/raw_order.csv")` executes a single-pass validation, aggregation, sorting, and export workflow:

1. **Opens and reads the input CSV**: Opens `filepath` using `utf-8` with `csv.reader`, handles the first row as an optional/empty or `timestamp` header, and catches `FileNotFoundError` and `OSError` on read.
2. **Applies sequential validation rules**: Evaluates column count, `order_id` presence and uniqueness, integer `timestamp > 0`, normalized `side` and `order_type`, `price` constraints (empty for `MARKET`, finite `decimal.Decimal > 0` for `LIMIT`), and integer `quantity > 0`.
3. **Maintains rejection state without polluting IDs**: Appends formatted messages to `rejected` and skips to the next row on failure, so invalid rows do not get added to `accepted` or `seen_ids`.
4. **Accumulates side and `LIMIT` metrics**: Increments `BUY`/`SELL` counts and total quantities, records `LIMIT` prices in `limit_prices`, and accumulates notional (`quantity * price`) and `LIMIT` quantities per side.
5. **Protects against empty subsets**: Uses `try/except ValueError` for `LIMIT` min/max/mean and explicit zero checks (`N/A`) for per-side `LIMIT` average prices.
6. **Sorts and writes artifacts**: Sorts `accepted` by `timestamp` ascending, writes `clean_orders.csv`, `rejected_orders.log`, and `validation_summary.txt` under an `OSError` guard, and prints the summary to stdout.

## Validation Rules and Rejection Format

Input files are expected to use the header `timestamp,order_id,side,order_type,price,quantity`. Failed rows are appended to `rejected_orders.log` in the format:

```text
Row <n> | order_id=<id> | reason=<reason>
```

Rules enforced on each row:

- **Columns**: Must contain exactly 6 fields; otherwise rejected with `Expected 6 columns` (attempting to extract `order_id` at index 1 if present).
- **`order_id`**: Stripped string must be non-empty (`Empty order_id`) and not already present in `seen_ids` (`Duplicate order_id`).
- **`timestamp`**: Must parse as an `int` (`Invalid timestamp`) and satisfy `ts > 0` (`Timestamp must be > 0`).
- **`side`**: Stripped and uppercased; must be in `{"BUY", "SELL"}` (`Invalid side`).
- **`order_type`**: Stripped and uppercased; must be in `{"LIMIT", "MARKET"}` (`Invalid order_type`).
- **`price`**:
  - For `MARKET`: must be `""` after stripping; any non-empty value is rejected (`Invalid price`).
  - For `LIMIT`: must parse via `decimal.Decimal`, satisfy `price > 0`, and satisfy `price.is_finite()` (`Invalid price`).
- **`quantity`**: Must parse as an `int` (`Invalid quantity`) and satisfy `quantity > 0` (`Invalid quantity`).

## Statistics and Summary Calculations

After reading the file, the validator computes:

- **Row counts**: `Rows read` (`accepted + rejected`), `Rows accepted`, and `Rows rejected`.
- **Total volumes**: Cumulative `BUY volume` and `SELL volume` across accepted orders (including both `LIMIT` and `MARKET` quantities).
- **LIMIT price extremes and mean**: `min`, `max`, and arithmetic mean over `limit_prices` (or `N/A` if there are no valid `LIMIT` orders).
- **Side-level LIMIT average prices**: `buy_tot / BUY_limit_qty` and `sell_tot / SELL_limit_qty` (or `N/A` when a side has zero accepted `LIMIT` quantity).

## Output Artifacts

Running the validator prints `summary` to stdout and writes three files in the current working directory:

- `clean_orders.csv`: CSV with header `timestamp,order_id,side,order_type,price,quantity` containing accepted orders sorted by ascending `timestamp`.
- `rejected_orders.log`: Plain-text log with one rejection entry per invalid row.
- `validation_summary.txt`: Plain-text snapshot of the counts, volumes, and `LIMIT` price statistics printed to the terminal.

## Running Locally

From the repository root in PowerShell (or another terminal):

```text
git clone https://github.com/marcocambi/cda-engine.git
cd cda-engine
python src/validator.py data/raw_order.csv
```

If `python` is not registered on your `PATH` in Windows, use the Python launcher:

```text
py src/validator.py data/raw_order.csv
```

After running, you can inspect the generated outputs from PowerShell:

```text
dir

Get-Content clean_orders.csv

Get-Content rejected_orders.log

Get-Content validation_summary.txt
```

## Smoke Testing and Edge Cases

`data/raw_order.csv` acts as a quick local sanity check covering missing/extra columns, empty and duplicate `order_id` values, zero/negative/non-integer/float timestamps, invalid `side` and `order_type` labels, `MARKET` orders with prices, `LIMIT` orders with missing/zero/negative prices, invalid quantities, and out-of-order timestamps.

## Known Limitations and Next Steps

- **Fixed output location & git hygiene**: Output files are written directly to the current working directory rather than a configurable output path; keep generated CSV/log/txt artifacts out of version control unless intentionally snapshotted.
- **Header & encoding edge cases**: Leading blank rows before the header or UTF-8 BOM (`utf-8-sig`) inputs can affect header detection.
- **Non-atomic writes**: If a later output file fails with `OSError`, earlier output files may already have been written or truncated.
- **Decimal formatting**: `LIMIT mean`, `BUY avg price`, and `SELL avg price` are emitted without display quantization/rounding.
- **Future modularization**: Separate pure validation/aggregation from file I/O to add `pytest` unit tests, then build the `Order`, `Book`, and matching modules.

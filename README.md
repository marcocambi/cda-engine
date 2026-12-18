# Continuous Double Auction (CDA) Matching Engine & Zero-Intelligence Market Simulator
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

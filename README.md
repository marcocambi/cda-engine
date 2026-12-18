# Continuous Double Auction (CDA) Matching Engine & Zero-Intelligence Market Simulator
[![Python Version](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A local-first Python order-stream validator built as the intake stage for a Continuous Double Auction (CDA) matching engine. Right now the repository focuses strictly on ingesting, validating, sorting, and summarizing 6-column CSV order files without cloud dependencies[cite: 1, 4, 5].

## Table of Contents

- [About](#about)
- [Why](#why)
- [Current Scope and Out of Scope](#current-scope-and-out-of-scope)
- [Repository Structure](#repository-structure)
- [What the Code Does Right Now](#what-the-code-does-right-now)
- [Validation Rules](#validation-rules)
- [Output Artifacts](#output-artifacts)
- [Running Locally](#running-locally)
- [Known Limitations and Next Steps](#known-limitations-and-next-steps)

## About

`cda-engine` starts from the data-hygiene boundary of a trading pipeline: before any order book or matching loop sees a raw CSV, malformed rows, duplicate identifiers, non-positive timestamps, or contradictory price/type combinations need to be caught and logged deterministically.

At this stage, the project contains `src/validator.py` and a sample/smoke dataset at `data/raw_order.csv`[cite: 1, 4, 5]. It uses the Python standard library (`csv`, `sys`, `decimal`) and writes its reports directly to disk so runs can be inspected offline in PowerShell or any local terminal.

## Why

Order-book bugs often start upstream as dirty inputs. A stray extra column, a duplicate `order_id`, a `MARKET` order carrying a price, or a `LIMIT` order with a zero or negative price can corrupt volumes, skew averages, or cause crashes later in a simulation.

Building the validator first makes those assumptions explicit in code and gives a repeatable local baseline—especially useful when working without a cloud IDE (such as Codespaces) and verifying edge cases against a known CSV fixture.

## Current Scope and Out of Scope

| Area | Status | Notes |
| :--- | :--- | :--- |
| **CSV ingestion & schema checks** | In scope | Enforces 6 columns, header detection, and per-field rules |
| **Duplicate `order_id` filtering** | In scope | Tracks seen IDs across the file and logs collisions |
| **Timestamp sorting & summary stats** | In scope | Sorts valid orders ascending; computes volumes and `LIMIT` stats |
| **Two-sided order book & matching** | Out of scope (for now) | No FIFO book, partial fills, trade tape, or price-time crossing yet |
| **Order lifecycle mutations** | Out of scope (for now) | No cancels, amends/replaces, expirations, or TIF flags (`IOC`/`FOK`) |
| **Agent-based / ZI simulation** | Out of scope (for now) | No Zero-Intelligence traders or surplus/efficiency metrics yet |
| **Networking & production infra** | Out of scope | No FIX/ITCH parsers, low-latency queues, or cloud services |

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

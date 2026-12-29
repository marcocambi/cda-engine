import csv
import sys
from pathlib import Path
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
  sys.path.insert(0,str(ROOT))

from src.validator import data_cleaner, validate_rows

def test_validate_rows_accepts_and_sorts_valid_orders():
    rows = [
        ["timestamp", "order_id", "side", "order_type", "price", "quantity"],
        ["300", "ORD-2", "SELL", "LIMIT", "102.00", "5"],
        ["100", "ORD-1", "BUY", "LIMIT", "100.00", "10"],
        ["200", "ORD-3", "BUY", "MARKET", "", "4"],
    ]

    accepted, rejected, summary = validate_rows(rows)

    assert rejected == []
    assert [o["order_id"] for o in accepted] == ["ORD-1", "ORD-3", "ORD-2"]
    assert accepted[0]["price"] == Decimal("100.00")
    assert "Rows read     : 3" in summary
    assert "Rows accepted : 3" in summary
    assert "Rows rejected : 0" in summary


def test_validate_rows_rejects_edge_cases_without_polluting_seen_ids():
    rows = [
        ["timestamp", "order_id", "side", "order_type", "price", "quantity"],
        ["100", "ORD-1", "BUY", "LIMIT", "100.50", "10"],
        ["150", "ORD-1", "SELL", "LIMIT", "101.00", "5"],   # dublicate
        ["200", "ORD-2", "BUY", "MARKET", "99.00", "2"],    # MARKET w/ price
        ["210", "ORD-3", "BUY", "LIMIT", "NaN", "2"],       # NaN
        ["220", "ORD-4", "BUY", "LIMIT", "Infinity", "2"],  # Infinity
        ["230", "ORD-5", "BUY", "LIMIT", "0", "2"],         # price <= 0
        ["240", "ORD-6", "BUY", "LIMIT", "100.00", "0"],    # qta <= 0
        ["250", "ORD-7", "HOLD", "LIMIT", "100.00", "1"],   # invalid side
        ["260", "", "BUY", "LIMIT", "100.00", "1"],         # no id
        ["270"],                                            # collunms != 6
    ]

    accepted, rejected, summary = validate_rows(rows)

    assert [o["order_id"] for o in accepted] == ["ORD-1"]
    assert len(rejected) == 9
    assert any("order_id=ORD-1 | reason=Duplicate order_id" in r for r in rejected)
    assert any("order_id=ORD-2 | reason=Invalid price" in r for r in rejected)
    assert any("order_id=ORD-3 | reason=Invalid price" in r for r in rejected)
    assert any("order_id=ORD-4 | reason=Invalid price" in r for r in rejected)
    assert any("order_id=ORD-5 | reason=Invalid price" in r for r in rejected)
    assert any("order_id=ORD-6 | reason=Invalid quantity" in r for r in rejected)
    assert any("order_id=ORD-7 | reason=Invalid side" in r for r in rejected)
    assert any("order_id=N/A | reason=Empty order_id" in r for r in rejected)
    assert any("order_id=ORD-7" not in r and "Expected 6 columns" in r for r in rejected)
    assert "Rows read     : 10" in summary


def test_validate_rows_only_market_sets_limit_stats_na():
    rows = [
        ["timestamp", "order_id", "side", "order_type", "price", "quantity"],
        ["10", "M-1", "BUY", "MARKET", "", "5"],
    ]

    accepted, rejected, summary = validate_rows(rows)

    assert len(accepted) == 1
    assert rejected == []
    assert "LIMIT min     : N/A" in summary
    assert "LIMIT max     : N/A" in summary
    assert "LIMIT mean    : N/A" in summary
    assert "BUY avg price : N/A" in summary
    assert "SELL avg price: N/A" in summary


def test_data_cleaner_writes_artifacts_in_tmp_path(tmp_path: Path, capsys):
    src_csv = tmp_path / "orders.csv"
    src_csv.write_text(
        "timestamp,order_id,side,order_type,price,quantity\n"
        "200,ORD-2,SELL,LIMIT,101.00,2\n"
        "100,ORD-1,BUY,LIMIT,100.00,3\n"
        "150,ORD-1,BUY,LIMIT,100.00,1\n",
        encoding="utf-8",
    )
    out_dir = tmp_path / "out"

    data_cleaner(str(src_csv), output_dir=str(out_dir))

    clean_rows = list(csv.DictReader((out_dir / "clean_orders.csv").open(encoding="utf-8")))
    assert [r["order_id"] for r in clean_rows] == ["ORD-1", "ORD-2"]
    assert "Duplicate order_id" in (out_dir / "rejected_orders.log").read_text(encoding="utf-8")
    assert (out_dir / "validation_summary.txt").exists()
    assert "Rows accepted : 2" in capsys.readouterr().out

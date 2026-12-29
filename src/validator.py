import csv
import sys
import decimal
from pathlib import Path

def data_cleaner(filepath="data/raw_order.csv",output_dir="."):
  out_path = Path(output_dir)
  out_path.mkdir(parents=True, exist_ok=True)
  accepted = []
  rejected = []
  seen_ids = set()
  buy_tot = decimal.Decimal("0")
  sell_tot = decimal.Decimal("0")
  BUY = 0
  SELL = 0
  SELL_qty = 0
  BUY_qty = 0
  SELL_limit_qty = 0
  BUY_limit_qty = 0
  limit_prices = []
  try:
    with open(filepath, "r", newline="", encoding="utf-8-sig") as file:
      reader = csv.reader(file)
      header_skipped = False
      for row_num, row in enumerate(reader, start=1):
        if not header_skipped:
          header_skipped = True
          if not row:
            continue
          if row[0].strip().lower() == "timestamp":
            continue

        if len(row) != 6:
          oid = row[1].strip() if len(row) > 1 and row[1].strip() else "N/A"
          rejected.append(
              f"Row {row_num} | order_id={oid} | reason=Expected 6 columns"
          )
          continue

        oid = row[1].strip()
        if not oid:
          rejected.append(
              f"Row {row_num} | order_id=N/A | reason=Empty order_id"
          )
          continue

        if oid in seen_ids:
          rejected.append(
              f"Row {row_num} | order_id={oid} | reason=Duplicate order_id"
          )
          continue

        try:
          ts = int(row[0].strip())
        except ValueError:
          rejected.append(
              f"Row {row_num} | order_id={oid} | reason=Invalid timestamp"
          )
          continue

        if ts <= 0:
          rejected.append(
              f"Row {row_num} | order_id={oid} | reason=Timestamp must be > 0"
          )
          continue

        side = row[2].strip().upper()
        if side not in {"BUY", "SELL"}:
          rejected.append(
              f"Row {row_num} | order_id={oid} | reason=Invalid side"
          )
          continue

        order_type = row[3].strip().upper()
        if order_type not in {"LIMIT", "MARKET"}:
          rejected.append(
              f"Row {row_num} | order_id={oid} | reason=Invalid order_type"
          )
          continue

        price = row[4].strip()
        if order_type == "MARKET":
          if price != "":
            rejected.append(
                f"Row {row_num} | order_id={oid} | reason=Invalid price"
            )
            continue

        elif order_type == "LIMIT":
          try:
            price = decimal.Decimal(price)
          except decimal.InvalidOperation:
            rejected.append(
                f"Row {row_num} | order_id={oid} | reason=Invalid price"
            )
            continue
          if not price.is_finite() or price <= 0:
            rejected.append(
                f"Row {row_num} | order_id={oid} | reason=Invalid price"
            )
            continue

        try:
          quantity = int(row[5].strip())
        except ValueError:
          rejected.append(
              f"Row {row_num} | order_id={oid} | reason=Invalid quantity"
          )
          continue
        if quantity <= 0:
          rejected.append(
              f"Row {row_num} | order_id={oid} | reason=Invalid quantity"
          )
          continue
        if side == "BUY":
          BUY += 1
          BUY_qty += quantity
          if order_type == "LIMIT":
            buy_tot += quantity * price
            BUY_limit_qty += quantity
        else:
          SELL += 1
          SELL_qty += quantity
          if order_type == "LIMIT":
            sell_tot += quantity * price
            SELL_limit_qty += quantity

        if order_type == "LIMIT":
          limit_prices.append(price)

        seen_ids.add(oid)
        order = {
            "timestamp": ts,
            "order_id": oid,
            "side": side,
            "order_type": order_type,
            "price": price,
            "quantity": quantity,
        }
        accepted.append(order)
  except FileNotFoundError:
    print(f"Errore: file non trovato -> {filepath}")
    return
  except OSError as e:
    print(f"Errore nella lettura del file {filepath}: {e}")
    return

  accepted.sort(key=lambda o: o["timestamp"])
  row_accepted = len(accepted)
  row_rejected = len(rejected)
  row_total = row_accepted + row_rejected
  if BUY_limit_qty != 0:
    buy_average = buy_tot / BUY_limit_qty
  else:
    buy_average = "N/A"
  if SELL_limit_qty != 0:
    sell_average = sell_tot / SELL_limit_qty
  else:
    sell_average = "N/A"
  try:
    MAXIMUM = max(limit_prices)
    MINIMUM = min(limit_prices)
    MEAN = sum(limit_prices) / len(limit_prices)
  except ValueError:
    MAXIMUM = "N/A"
    MINIMUM = "N/A"
    MEAN = "N/A"

  summary = "\n".join([
      "=== Order Validation Summary ===",
      f"Rows read     : {row_total}",
      f"Rows accepted : {row_accepted}",
      f"Rows rejected : {row_rejected}",
      f"BUY volume    : {BUY_qty}",
      f"SELL volume   : {SELL_qty}",
      f"LIMIT min     : {MINIMUM}",
      f"LIMIT max     : {MAXIMUM}",
      f"LIMIT mean    : {MEAN}",
      f"BUY avg price : {buy_average}",
      f"SELL avg price: {sell_average}",
  ])
  clean_file_path = out_path / "clean_orders.csv"
  log_file_path = out_path / "rejected_orders.log"
  summary_file_path = out_path / "validation_summary.txt"
  try:
    with open(
        clean_file_path, "w", newline="", encoding="utf-8"
    ) as clean_file:
      fieldnames = [
          "timestamp",
          "order_id",
          "side",
          "order_type",
          "price",
          "quantity",
      ]
      writer = csv.DictWriter(clean_file, fieldnames=fieldnames)
      writer.writeheader()
      writer.writerows(accepted)

    with open(log_file_path, "w", encoding="utf-8") as log_file:
      for entry in rejected:
        log_file.write(entry + "\n")

    with open(summary_file_path, "w", encoding="utf-8") as summary_file:
      summary_file.write(summary + "\n")
  except OSError as e:
    print(f"Errore nella scrittura dei file di output: {e}")
    return

  print(summary)


if __name__ == "__main__":
  target_file = sys.argv[1] if len(sys.argv) > 1 else "data/raw_order.csv"
  data_cleaner(target_file)

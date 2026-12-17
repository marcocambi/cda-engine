import csv
import sys


def data_cleaner(filepath="data/raw_order.csv"):
  accepted = []
  rejected = []
  seen_ids = set()

  with open(filepath, "r", newline="", encoding="utf-8") as file:
    reader = csv.reader(file)
    for row_num, row in enumerate(reader, start=1):
      if row_num == 1:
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
        if price <= 0:
          rejected.append(
            f"Row {row_num} | order_id={oid} | reason=Invalid price"
        )
        continue
      
      quantity = row[5].strip()
      if quantity <= 0:
        rejected.append(
          f"Row {row_num} | order_id={oid} | reason=Invalid quantity"
        )
        continue

      seen_ids.add(oid)
      order = {
          "timestamp": ts,
          "order_id": oid,
          "side": side,
          "order_type": order_type,
          "price": row[4].strip(),
          "quantity": row[5].strip(),
      }
      accepted.append(order)

  accepted.sort(key=lambda o: o["timestamp"])

  with open(
      "clean_orders.csv", "w", newline="", encoding="utf-8"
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

  with open("rejected_orders.log", "w", encoding="utf-8") as log_file:
    for entry in rejected:
      log_file.write(entry + "\n")


if __name__ == "__main__":
  target_file = sys.argv[1] if len(sys.argv) > 1 else "data/raw_order.csv"
  data_cleaner(target_file)

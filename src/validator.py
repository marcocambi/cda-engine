def data_cleaner(raworder.csv):
  timestamp = []
  with open ("raworder.csv","r") as file:
    for line in file:
      timestamp,order_id,side,order_type,price,quantity = line.rstrip().split(",")
      order = {}
      order ["timestamp"] = timestamp
      order ["order_id"] = order_id
      
      timestamps.append(timestamp)
    for timestamp in sorted(timestamps):
      

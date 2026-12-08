import sys,csv
def data_cleaner(filepath="data/raw_order.csv"):
  timestamps = []
  with open (filepath,"r",newline="") as file:
    row = csv.reader(file)
    for line in file:

      row = []
      
      if len(row) == 6:
        timestamp,order_id,side,order_type,price,quantity = line.rstrip().split(",")
        order = {}
        order ["timestamp"] = timestamp
        order ["order_id"] = order_id
        timestamps.append(timestamp)
      else:
        return "Insert 6 arguments in the CSV file "
    timestamps.sort()
    for timestamp in timestamps:
      if(timestamp < 0):
        return "Timestamp must be greater than 0"
      else:


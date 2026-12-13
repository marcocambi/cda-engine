import sys,csv
def data_cleaner(filepath="data/raw_order.csv"):
  timestamps = []
  with open (filepath,"r",newline="") as file:
    reader = csv.reader(file)
    i = 0
    for row in reader:
      if(i == 0):
        i+=1
      else:
        if len(row) == 6:
      
          order = {}
          order ["timestamp"] = row[0]
          order ["order_id"] = row[1]
          try:
            ts = int(row[0])
            if(ts>0):
              timestamps.append(ts)
            else:
              print("Insert 6 arguments in the CSV file ")
            timestamps.sort()
            for timestamp in timestamps:
                order.index(timestamp)
          except ValueError:
            print("Only numbers in the first column")      
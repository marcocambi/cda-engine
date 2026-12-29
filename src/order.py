from decimal import Decimal


class Order:
    def __init__(self, timestamp, order_id, side, order_type, price, quantity):
        self.timestamp = timestamp
        self.order_id = order_id
        self.side = side.upper()
        self.order_type = order_type.upper()
        self.price = price
        self.quantity = quantity
        self.remaining_qty = quantity

    def fill(self, qty):
        if qty <= 0 or qty > self.remaining_qty:
            raise ValueError("invalid qty")
        self.remaining_qty -= qty

    def is_filled(self):
        return self.remaining_qty == 0

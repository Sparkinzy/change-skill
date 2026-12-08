class LineItem:
    def __init__(self, name, unit_price, qty):
        self.name = name
        self.unit_price = unit_price
        self.qty = qty


class Order:
    def __init__(self, items):
        self.items = list(items)

    def subtotal(self):
        return sum(i.unit_price * i.qty for i in self.items)

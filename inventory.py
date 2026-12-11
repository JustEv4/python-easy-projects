class Inventory:
    def __init__(self, items={}):                    # BUG 1: mutable default
        self.items = items

    def add(self, name, qty):
        if name in self.items:
            self.items[name] += qty
        else:
            self.items[name] = qty

    def remove(self, name, qty):
        self.items[name] -= qty                      # BUG 2: no KeyError / negative-stock check

    def total_value(self, prices):
        total = 0
        for name, qty in self.items.items():
            total += prices[name] * qty              # BUG 3: KeyError if price missing
        return total

    def restock(self, name):
        self.add(name, self.items[name] * 0.1)       # BUG 4: int *= float → not validated

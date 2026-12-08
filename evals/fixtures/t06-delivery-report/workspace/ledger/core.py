class Ledger:
    def __init__(self):
        self.entries = []

    def add(self, amount, note=""):
        self.entries.append({"amount": amount, "note": note})

    def balance(self):
        return sum(e["amount"] for e in self.entries)

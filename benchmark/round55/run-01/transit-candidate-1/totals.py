def remaining(issued, used):
    balance = int(issued) - int(used)
    return balance if balance > 0 else 0

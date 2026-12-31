def balance(total, paid):
    remaining = total - paid
    if remaining < 0:
        return 0.0
    return round(remaining, 2)

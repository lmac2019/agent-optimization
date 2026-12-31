def remaining(issued, used):
    return max(int(issued) - int(used), 0)

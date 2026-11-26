"""Small fictional order calculator. Money is represented in integer cents."""

def total_cents(items, discount_percent=0):
    subtotal = sum(item['price_cents'] * item['quantity'] for item in items)
    return subtotal - subtotal * discount_percent // 100

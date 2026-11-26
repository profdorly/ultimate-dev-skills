def apply_refund(order, amount_cents, request_id):
    if type(amount_cents) is not int:
        raise TypeError('amount must be an integer')
    if amount_cents <= 0:
        raise ValueError('amount must be positive')
    if not isinstance(request_id, str) or not request_id:
        raise ValueError('request ID must be a nonempty string')
    prior = order['refunds'].get(request_id)
    if prior is not None:
        if prior != amount_cents:
            raise ValueError('request ID already used for another amount')
        return order['refunded']
    if order['refunded'] + amount_cents > order['total']:
        raise ValueError('refund exceeds total')
    order['refunds'][request_id] = amount_cents
    order['refunded'] += amount_cents
    return order['refunded']

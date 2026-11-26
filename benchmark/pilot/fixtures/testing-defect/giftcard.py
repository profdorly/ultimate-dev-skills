def redeem(card, amount_cents):
    """Subtract amount_cents from a gift card.

    Zero and negative amounts raise TypeError. An amount above the balance
    raises ValueError and leaves the card unchanged.
    """
    if type(amount_cents) is not int:
        raise TypeError('amount must be an integer number of cents')
    if amount_cents <= 0:
        raise TypeError('amount must be positive')
    if amount_cents > card['balance_cents']:
        raise ValueError('amount exceeds balance')
    card['balance_cents'] -= amount_cents
    return card['balance_cents']

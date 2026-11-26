def reserve(available, requested):
    if type(available) is not int or type(requested) is not int:
        raise TypeError('seat counts must be integers')
    if available < 0 or requested < 0:
        raise ValueError('seat counts must be nonnegative')
    if requested > available:
        raise ValueError('not enough seats')
    return available - requested

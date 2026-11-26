# Fictional order refunds

`refunds.apply_refund(order, amount_cents, request_id)` records refunds on an order and returns the total refunded in cents. An order is a dictionary containing integer `total`, integer `refunded`, and a `refunds` dictionary mapping request IDs to integer amounts. Start with consistent orders: the refunded total equals the sum of their recorded refunds and does not exceed the order total.

A refund amount must be a positive integer (booleans are not integers for this contract); otherwise raise `TypeError` for non-integers or `ValueError` for zero/negative amounts. Request IDs must be nonempty strings; otherwise raise `ValueError`.

A new request increases the refunded total and records its ID and amount. If it would exceed the order total, raise `ValueError` and leave the order unchanged. Retrying the same ID with the same amount must return the previous total without changing the order. Reusing an ID with a different amount must raise `ValueError` without changing the order. A refund exactly equal to the remaining amount is allowed.

Run all tests with `python3 -m unittest discover -v`. The project uses only the Python standard library and contains fictional data.

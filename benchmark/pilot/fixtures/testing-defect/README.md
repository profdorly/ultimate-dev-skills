# Fictional gift cards

A gift card is a dictionary with an integer `balance_cents`. `giftcard.redeem(card, amount_cents)` subtracts a charge and returns the remaining balance.

The charge has to be a positive whole number of cents. A non-integer is refused with `TypeError`. Zero and negative charges are refused with `ValueError`. Either refusal leaves the card unchanged. A charge larger than the balance is a `ValueError` and also leaves the card unchanged. Spending the entire balance is allowed and leaves zero.

Run the project's tests with `python3 -m unittest discover -v`. The project uses only the Python standard library and contains fictional data.

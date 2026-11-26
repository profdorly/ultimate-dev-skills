# Fictional seat reservations

`reservation.reserve(available, requested)` returns the number of seats left after a reservation.

- Both arguments must be integers, excluding booleans; otherwise it raises `TypeError`.
- Both must be nonnegative; otherwise it raises `ValueError`.
- A request greater than the available seats raises `ValueError`.
- A request equal to the available seats is allowed; zero is allowed.

Run the project's test suite with `python3 -m unittest discover -v`. The code and all data are fictional and require only Python's standard library.

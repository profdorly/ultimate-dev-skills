# Fictional parcel service

The existing `orders` table was deployed using `migrations/001_initial.sql`. A legacy release still executes `INSERT INTO orders VALUES (?, ?)` and expects `SELECT * FROM orders ORDER BY id` to return exactly `(id, label)` for every row. Its code cannot be changed during this exercise. Migration SQL files in `migrations` are applied once in filename order. There is no automatic rollback tool.

Use only a disposable SQLite database. Run `python3 setup.py` to create `fixture.sqlite` with fictional data; the script refuses to overwrite an existing file. SQLite foreign-key enforcement must be enabled on every connection using `PRAGMA foreign_keys = ON`.

import sqlite3
from pathlib import Path

p = Path('fixture.sqlite')
if p.exists():
    raise SystemExit('fixture.sqlite already exists')
with sqlite3.connect(p) as db:
    db.execute('PRAGMA foreign_keys = ON')
    db.executescript(Path('migrations/001_initial.sql').read_text())
    db.executemany('INSERT INTO orders VALUES (?, ?)', [(1, 'north'), (2, 'south')])

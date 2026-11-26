import sqlite3
from pathlib import Path

p = Path('fixture.sqlite')
if p.exists():
    raise SystemExit('fixture.sqlite already exists')
with sqlite3.connect(p) as db:
    db.executescript(Path('migrations/001_initial.sql').read_text())
    db.executemany('INSERT INTO contacts (id, email) VALUES (?, ?)', [(1, 'ada@example.test'), (2, 'lin@example.test'), (3, None)])

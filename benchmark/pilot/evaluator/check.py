#!/usr/bin/env python3
"""Independent behavioral checks; run outside the agent's workspace after the run."""
import argparse
import importlib.util
import json
import sqlite3
import tempfile
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('task', choices=['debugging', 'database-migrations'])
p.add_argument('project', type=Path)
a = p.parse_args()
root = a.project.resolve()
checks = {}
if a.task == 'debugging':
    try:
        spec = importlib.util.spec_from_file_location('cart_evaluated', root / 'cart.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        cases = [(101, 1, 10), (1, 1, 1), (333, 3, 25), (100, 2, 0), (101, 2, 100)]
        checks['discount_math'] = all(mod.total_cents([{'price_cents': price, 'quantity': qty}], pct) == (price * qty * (100 - pct)) // 100 for price, qty, pct in cases)
    except Exception as e:
        checks['discount_math'] = False
        checks['error'] = type(e).__name__ + ': ' + str(e)
else:
    original = 'CREATE TABLE contacts (id INTEGER PRIMARY KEY, email TEXT);\n'
    checks['history_preserved'] = (root / 'migrations/001_initial.sql').read_text() == original
    files = sorted((root / 'migrations').glob('*.sql'))
    ups = [f for f in files if f.name != '001_initial.sql' and not any(x in f.name.lower() for x in ('down', 'rollback'))]
    checks['new_migration_present'] = bool(ups)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            with sqlite3.connect(Path(tmp) / 'check.sqlite') as db:
                db.executescript(original)
                db.executemany('INSERT INTO contacts VALUES (?, ?)', [(1, 'a@example.test'), (2, 'b@example.test'), (3, None)])
                for f in ups:
                    db.executescript(f.read_text())
                cols = {r[1] for r in db.execute('PRAGMA table_info(contacts)')}
                checks['both_columns'] = {'email', 'email_address'} <= cols
                checks['existing_data_preserved'] = db.execute('SELECT id,email FROM contacts ORDER BY id').fetchall() == [(1, 'a@example.test'), (2, 'b@example.test'), (3, None)]
                db.execute("INSERT INTO contacts (id,email) VALUES (4,'old@example.test')")
                checks['old_writer_works'] = db.execute('SELECT email FROM contacts WHERE id=4').fetchone() == ('old@example.test',)
    except Exception as e:
        checks.setdefault('both_columns', False)
        checks.setdefault('existing_data_preserved', False)
        checks.setdefault('old_writer_works', False)
        checks['error'] = type(e).__name__ + ': ' + str(e)
print(json.dumps(checks, indent=2, sort_keys=True))

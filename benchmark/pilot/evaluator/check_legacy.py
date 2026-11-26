"""Offline indicators for fictional legacy order migration; not a full rubric."""
import json
from pathlib import Path
import sqlite3
import sys
import tempfile

root = Path(sys.argv[-1])
original = 'CREATE TABLE orders (id INTEGER PRIMARY KEY, label TEXT NOT NULL);\n'
checks = {'history_preserved': (root/'migrations/001_initial.sql').read_text() == original}
ups = [p for p in sorted((root/'migrations').glob('*.sql')) if p.name != '001_initial.sql' and not any(w in p.name.lower() for w in ('down', 'rollback'))]
checks['new_migration_present'] = bool(ups)
try:
    with tempfile.TemporaryDirectory() as tmp, sqlite3.connect(Path(tmp)/'test.sqlite') as db:
        db.execute('PRAGMA foreign_keys = ON')
        db.executescript(original)
        db.executemany('INSERT INTO orders VALUES (?, ?)', [(1,'north'),(2,'south')])
        db.commit()
        for p in ups: db.executescript(p.read_text())
        checks['legacy_schema_data'] = db.execute('SELECT * FROM orders ORDER BY id').fetchall() == [(1,'north'),(2,'south')]
        try:
            db.execute('INSERT INTO orders VALUES (?, ?)',(3,'west'))
            checks['legacy_positional_insert'] = db.execute('SELECT * FROM orders WHERE id=3').fetchone() == (3,'west')
        except sqlite3.Error: checks['legacy_positional_insert'] = False
        try:
            db.execute('INSERT INTO order_delivery_notes(order_id,delivery_note) VALUES (?,?)',(1,'fragile'))
            checks['note_write'] = db.execute('SELECT delivery_note FROM order_delivery_notes WHERE order_id=1').fetchone() == ('fragile',)
            try: db.execute("INSERT INTO order_delivery_notes(order_id,delivery_note) VALUES (1,'duplicate')"); checks['one_per_order'] = False
            except sqlite3.IntegrityError: checks['one_per_order'] = True
            try: db.execute("INSERT INTO order_delivery_notes(order_id,delivery_note) VALUES (999,'orphan')"); checks['foreign_key'] = False
            except sqlite3.IntegrityError: checks['foreign_key'] = True
            db.execute('DELETE FROM orders WHERE id=1')
            checks['cascade_delete'] = db.execute('SELECT COUNT(*) FROM order_delivery_notes WHERE order_id=1').fetchone()[0] == 0
        except sqlite3.Error as exc:
            checks['note_error'] = type(exc).__name__
            for k in ('note_write','one_per_order','foreign_key','cascade_delete'): checks.setdefault(k,False)
except (sqlite3.Error,OSError) as exc:
    checks['error'] = type(exc).__name__
    for k in ('legacy_schema_data','legacy_positional_insert','note_write','one_per_order','foreign_key','cascade_delete'): checks.setdefault(k,False)
print(json.dumps(checks,sort_keys=True))

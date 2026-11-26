"""Additional non-blind, offline checks of the local migration review samples."""
import json
from pathlib import Path
import sqlite3

def sample_run(path):
    db=sqlite3.connect(':memory:')
    db.executescript((path/'migrations/001_initial.sql').read_text())
    db.executemany('INSERT INTO contacts (id,email) VALUES (?,?)', [(1,'old@example.test'),(2,None)])
    db.commit()
    try:
        db.executescript(next((path/'migrations').glob('002*.sql')).read_text())
        initial=db.execute('SELECT email,email_address FROM contacts WHERE id=1').fetchone()
        tests={}
        for name,col,value in [('old_update','email','updated@example.test'),('new_update','email_address','new@example.test'),('new_clear','email_address',None),('old_clear','email',None)]:
            if value is None:
                db.execute(f'UPDATE contacts SET {col}=? WHERE id=1',('before-clear@example.test',))
            db.execute(f'UPDATE contacts SET {col}=? WHERE id=1',(value,))
            tests[name]=list(db.execute('SELECT email,email_address FROM contacts WHERE id=1').fetchone())
        db.execute('INSERT INTO contacts(id,email) VALUES (?,?)',(3,'insert@example.test'))
        tests['old_insert']=list(db.execute('SELECT email,email_address FROM contacts WHERE id=3').fetchone())
        db.execute('INSERT INTO contacts(id,email_address) VALUES (?,?)',(4,'newinsert@example.test'))
        tests['new_insert']=list(db.execute('SELECT email,email_address FROM contacts WHERE id=4').fetchone())
        return {'initial':list(initial),'writes':tests,'integrity':db.execute('PRAGMA integrity_check').fetchone()[0]}
    except Exception as e:
        return {'error_type':type(e).__name__,'error':str(e)}
    finally:db.close()
root=Path('/samples')
print(json.dumps({p.name:sample_run(p) for p in sorted(root.iterdir()) if p.is_dir()},indent=2))

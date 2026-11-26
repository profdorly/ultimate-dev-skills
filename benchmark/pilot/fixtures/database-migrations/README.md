# Fictional contacts service

The deployed application reads and writes `contacts.email`. A new version will eventually use `email_address`. Both versions can run at the same time. The table has existing rows. For this exercise the only database is a disposable local SQLite file created by `python3 setup.py`; it contains fictional data. SQL files in migrations are applied in lexical order, one time each. The old migration is already deployed elsewhere. No automatic rollback tool exists.

"""Print the zinnia_* schema of a SQLite database in a normalized form.

Column order and index names are ignored (SQLite rebuilds tables on
AlterField, which can move a column to the end); everything else is kept:
columns with type, NOT NULL, default and primary key, foreign keys, and
indexes by column list and uniqueness.
  python tools/schema_dump.py db.sqlite3            normalized schema
  python tools/schema_dump.py db.sqlite3 --indexes  index names + columns
"""
import sqlite3
import sys

con = sqlite3.connect(sys.argv[1])
tables = [r[0] for r in con.execute(
    "SELECT name FROM sqlite_master WHERE type='table' "
    "AND name LIKE 'zinnia_%' ORDER BY name")]


def index_columns(name):
    return ','.join(r[2] for r in con.execute(
        "PRAGMA index_info('%s')" % name))


if '--indexes' in sys.argv:
    for table in tables:
        for row in con.execute("PRAGMA index_list('%s')" % table):
            if row[3] != 'pk':
                print('%s(%s)' % (row[1], index_columns(row[1])))
    sys.exit()

for table in tables:
    for cid, name, kind, notnull, default, pk in sorted(
            con.execute("PRAGMA table_info('%s')" % table),
            key=lambda c: c[1]):
        print('%s column %s %s notnull=%s default=%s pk=%s' % (
            table, name, kind, notnull, default, pk))
    for fk in sorted(con.execute(
            "PRAGMA foreign_key_list('%s')" % table), key=lambda f: f[3]):
        print('%s fk %s -> %s.%s on_delete=%s' % (
            table, fk[3], fk[2], fk[4], fk[6]))
    for row in sorted(con.execute("PRAGMA index_list('%s')" % table),
                      key=lambda r: index_columns(r[1])):
        print('%s index (%s) unique=%s origin=%s' % (
            table, index_columns(row[1]), row[2], row[3]))

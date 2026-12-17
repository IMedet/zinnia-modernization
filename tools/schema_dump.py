"""Print the zinnia_* schema of a SQLite database (index names masked)."""
import re
import sqlite3
import sys

con = sqlite3.connect(sys.argv[1])
rows = con.execute("SELECT type, name, sql FROM sqlite_master "
                   "WHERE tbl_name LIKE 'zinnia_%' AND sql IS NOT NULL")
for kind, name, sql in sorted(rows):
    if '--indexes' in sys.argv:
        if kind == 'index':
            cols = [r[2] for r in
                    con.execute("PRAGMA index_info('%s')" % name)]
            print('%s(%s)' % (name, ','.join(cols)))
    else:
        print(re.sub(r'INDEX "[^"]*"', 'INDEX <name>', sql))

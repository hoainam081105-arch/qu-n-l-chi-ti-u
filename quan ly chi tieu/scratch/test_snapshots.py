import sys
import os
sys.path.insert(0, r"d:\quan ly chi tieu")
from config.db import get_db

conn = get_db()
c = conn.cursor()
c.execute("SELECT trans_date, note FROM transactions WHERE user_id = 1 AND note LIKE '%[SYSTEM_AUDIT]%' ORDER BY id DESC LIMIT 5")
for row in c.fetchall():
    print(row[0], "->", row[1])

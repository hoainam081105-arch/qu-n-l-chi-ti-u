import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.db import DB_PATH, init_db, get_db

# Remove old db and re-initialize from SQL dump
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

init_db()

conn = get_db()
cursor = conn.cursor()

print("=== INTEGRATION VERIFICATION ===")
cursor.execute("SELECT id, username, fullname, email FROM users")
users = cursor.fetchall()
for u in users:
    print(f"User: id={u['id']}, username={u['username']}, fullname={u['fullname']}, email={u['email']}")

cursor.execute("SELECT COUNT(*) FROM wallets")
print("Wallets count:", cursor.fetchone()[0])

cursor.execute("SELECT id, wallet_name, balance, color FROM wallets WHERE user_id = 1")
for w in cursor.fetchall():
    print(f"  Wallet 1: {w['wallet_name']} -> {w['balance']:,.0f} VND")

cursor.execute("SELECT COUNT(*) FROM categories")
print("Categories count:", cursor.fetchone()[0])

cursor.execute("SELECT COUNT(*) FROM goals")
print("Goals count:", cursor.fetchone()[0])
cursor.execute("SELECT id, goal_name, target_amount, saved_amount, deadline, status FROM goals")
for g in cursor.fetchall():
    print(f"  Goal: {g['goal_name']} -> saved {g['saved_amount']:,.0f} / {g['target_amount']:,.0f} ({g['status']})")

cursor.execute("SELECT COUNT(*) FROM budgets")
print("Budgets count:", cursor.fetchone()[0])

cursor.execute("SELECT COUNT(*) FROM transactions")
print("Total transactions count:", cursor.fetchone()[0])

cursor.execute("SELECT COUNT(*) FROM transactions WHERE user_id = 1")
print("User 1 transactions count:", cursor.fetchone()[0])

cursor.execute("SELECT COUNT(*) FROM transactions WHERE user_id = 1 AND (note NOT LIKE '%[SYSTEM_AUDIT]%' OR note IS NULL)")
print("User 1 non-audit transactions:", cursor.fetchone()[0])

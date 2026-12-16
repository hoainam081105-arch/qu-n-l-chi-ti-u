import sqlite3
import os
import re
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

DB_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(DB_DIR, 'moneyflow.db')
SQL_DUMP_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'if0_42706526_moneyflow.sql')
TEMP_SQL_DUMP_PATH = r'c:\Users\ADMIN\AppData\Local\Temp\317aa3c2-44c0-4af3-840e-f62cef79ad6a_if0_42706526_moneyflow.sql.zip.d6a\if0_42706526_moneyflow.sql'

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    # 1. users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        fullname TEXT NOT NULL,
        email TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # 2. categories table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        category_name TEXT NOT NULL,
        type TEXT NOT NULL,
        icon TEXT DEFAULT 'fa-tag',
        color TEXT DEFAULT '#64748b',
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)

    # 3. wallets table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS wallets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        wallet_name TEXT NOT NULL,
        balance REAL DEFAULT 0.0,
        icon TEXT DEFAULT 'fa-wallet',
        color TEXT DEFAULT '#2962ff',
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)

    # 4. transactions table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        trans_date TEXT NOT NULL,
        amount REAL NOT NULL,
        type TEXT NOT NULL,
        category_id INTEGER,
        wallet_id INTEGER,
        to_wallet_id INTEGER,
        note TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY(category_id) REFERENCES categories(id) ON DELETE SET NULL,
        FOREIGN KEY(wallet_id) REFERENCES wallets(id) ON DELETE SET NULL,
        FOREIGN KEY(to_wallet_id) REFERENCES wallets(id) ON DELETE SET NULL
    )
    """)

    # 5. budgets table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS budgets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        category_id INTEGER NOT NULL,
        amount_limit REAL NOT NULL,
        month_year TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY(category_id) REFERENCES categories(id) ON DELETE CASCADE,
        UNIQUE(user_id, category_id, month_year)
    )
    """)

    # 6. goals table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS goals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        goal_name TEXT NOT NULL,
        target_amount REAL NOT NULL,
        saved_amount REAL DEFAULT 0.0,
        deadline TEXT,
        color TEXT DEFAULT '#f59e0b',
        icon TEXT DEFAULT 'fa-bullseye',
        status TEXT DEFAULT 'active',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)

    conn.commit()

    # Import SQL Dump if database is empty
    cursor.execute("SELECT COUNT(*) as count FROM users")
    if cursor.fetchone()['count'] == 0:
        import_from_sql_dump(conn)
    else:
        # Check if transactions from SQL dump are present
        cursor.execute("SELECT COUNT(*) as count FROM transactions")
        if cursor.fetchone()['count'] < 10:
            import_from_sql_dump(conn)

    conn.close()

def _clean_sql_val(v):
    v = v.strip()
    if v.upper() == 'NULL':
        return None
    if (v.startswith("'") and v.endswith("'")) or (v.startswith('"') and v.endswith('"')):
        unquoted = v[1:-1]
        unquoted = unquoted.replace(r"\'", "'").replace(r'\"', '"').replace(r'\\', '\\')
        return unquoted
    try:
        if '.' in v:
            return float(v)
        return int(v)
    except ValueError:
        return v

def _parse_sql_file(sql_path):
    if not os.path.exists(sql_path):
        return None
    with open(sql_path, 'r', encoding='utf-8', errors='ignore') as f:
        sql_text = f.read()

    data = {}
    stmt_pattern = re.compile(r'INSERT INTO `(\w+)` \s*\((.*?)\)\s* VALUES\s*(.*?);', re.DOTALL)
    
    for match in stmt_pattern.finditer(sql_text):
        table = match.group(1)
        cols = [c.strip().strip('`') for c in match.group(2).split(',')]
        vals_block = match.group(3).strip()
        
        rows = []
        in_str = False
        quote_char = None
        curr_row = []
        curr_val = []
        in_tuple = False
        i = 0
        n = len(vals_block)
        
        while i < n:
            ch = vals_block[i]
            if not in_tuple:
                if ch == '(':
                    in_tuple = True
                    curr_row = []
                    curr_val = []
            else:
                if in_str:
                    if ch == '\\' and i + 1 < n:
                        curr_val.append(ch)
                        curr_val.append(vals_block[i+1])
                        i += 1
                    elif ch == quote_char:
                        in_str = False
                        curr_val.append(ch)
                    else:
                        curr_val.append(ch)
                else:
                    if ch in ("'", '"'):
                        in_str = True
                        quote_char = ch
                        curr_val.append(ch)
                    elif ch == ',':
                        val_str = ''.join(curr_val)
                        curr_row.append(_clean_sql_val(val_str))
                        curr_val = []
                    elif ch == ')':
                        val_str = ''.join(curr_val)
                        curr_row.append(_clean_sql_val(val_str))
                        rows.append(curr_row)
                        in_tuple = False
                        curr_row = []
                        curr_val = []
                    else:
                        curr_val.append(ch)
            i += 1
            
        if table not in data:
            data[table] = {'cols': cols, 'rows': []}
        data[table]['rows'].extend(rows)
        
    return data

def import_from_sql_dump(conn):
    sql_path = SQL_DUMP_PATH
    if not os.path.exists(sql_path):
        sql_path = TEMP_SQL_DUMP_PATH

    if not os.path.exists(sql_path):
        print(f"SQL dump file not found at {sql_path}. Seeding default data.")
        seed_fallback_data(conn)
        return

    print(f"Integrating database from SQL dump: {sql_path}...")
    parsed = _parse_sql_file(sql_path)
    if not parsed:
        print("Failed to parse SQL dump. Seeding default data.")
        seed_fallback_data(conn)
        return

    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = OFF")

    # Clear existing tables to ensure clean import of original IDs
    cursor.execute("DELETE FROM transactions")
    cursor.execute("DELETE FROM budgets")
    cursor.execute("DELETE FROM goals")
    cursor.execute("DELETE FROM wallets")
    cursor.execute("DELETE FROM categories")
    cursor.execute("DELETE FROM users")

    # 1. Import Users
    if 'users' in parsed:
        t_users = parsed['users']
        col_idx = {col: i for i, col in enumerate(t_users['cols'])}
        for r in t_users['rows']:
            u_id = r[col_idx['id']]
            u_name = r[col_idx['username']]
            u_pwd = r[col_idx['password']]
            u_full = r[col_idx['fullname']]
            u_email = r[col_idx['email']]
            u_created = r[col_idx.get('created_at', -1)] if 'created_at' in col_idx else None
            cursor.execute(
                "INSERT INTO users (id, username, password_hash, fullname, email, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (u_id, u_name, u_pwd, u_full, u_email, u_created)
            )

    # 2. Import Categories
    if 'categories' in parsed:
        t_cats = parsed['categories']
        col_idx = {col: i for i, col in enumerate(t_cats['cols'])}
        for r in t_cats['rows']:
            c_id = r[col_idx['id']]
            c_uid = r[col_idx['user_id']]
            c_name = r[col_idx['category_name']]
            c_type = r[col_idx.get('category_type', col_idx.get('type', 0))]
            c_icon = r[col_idx.get('icon', 0)] or 'fa-tag'
            c_color = r[col_idx.get('color', 0)] or '#64748b'
            cursor.execute(
                "INSERT INTO categories (id, user_id, category_name, type, icon, color) VALUES (?, ?, ?, ?, ?, ?)",
                (c_id, c_uid, c_name, c_type, c_icon, c_color)
            )

    # 3. Import Wallets
    if 'wallets' in parsed:
        t_wallets = parsed['wallets']
        col_idx = {col: i for i, col in enumerate(t_wallets['cols'])}
        for r in t_wallets['rows']:
            w_id = r[col_idx['id']]
            w_uid = r[col_idx['user_id']]
            w_name = r[col_idx['wallet_name']]
            w_bal = float(r[col_idx['balance']] or 0.0)
            w_icon = r[col_idx.get('icon', 0)] or 'fa-wallet'
            w_color = r[col_idx.get('color', 0)] or '#2962ff'
            cursor.execute(
                "INSERT INTO wallets (id, user_id, wallet_name, balance, icon, color) VALUES (?, ?, ?, ?, ?, ?)",
                (w_id, w_uid, w_name, w_bal, w_icon, w_color)
            )

    # 4. Import Goals
    if 'goals' in parsed:
        t_goals = parsed['goals']
        col_idx = {col: i for i, col in enumerate(t_goals['cols'])}
        for r in t_goals['rows']:
            g_id = r[col_idx['id']]
            g_uid = r[col_idx['user_id']]
            g_name = r[col_idx['goal_name']]
            g_target = float(r[col_idx['target_amount']] or 0.0)
            g_saved = float(r[col_idx['saved_amount']] or 0.0)
            g_deadline = r[col_idx['deadline']]
            g_status = r[col_idx.get('status', 0)] or 'active'
            g_icon = r[col_idx.get('icon', 0)] or 'fa-bullseye'
            g_color = r[col_idx.get('color', 0)] or '#f59e0b'
            g_created = r[col_idx.get('created_at', 0)] if 'created_at' in col_idx else None
            cursor.execute(
                """
                INSERT INTO goals (id, user_id, goal_name, target_amount, saved_amount, deadline, status, icon, color, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (g_id, g_uid, g_name, g_target, g_saved, g_deadline, g_status, g_icon, g_color, g_created)
            )

    # 5. Import Budgets
    if 'budgets' in parsed:
        t_budgets = parsed['budgets']
        col_idx = {col: i for i, col in enumerate(t_budgets['cols'])}
        for r in t_budgets['rows']:
            b_id = r[col_idx['id']]
            b_uid = r[col_idx['user_id']]
            b_cid = r[col_idx['category_id']]
            b_my = r[col_idx['month_year']]
            b_amt = float(r[col_idx.get('amount', col_idx.get('amount_limit', 0))] or 0.0)
            cursor.execute(
                "INSERT INTO budgets (id, user_id, category_id, amount_limit, month_year) VALUES (?, ?, ?, ?, ?)",
                (b_id, b_uid, b_cid, b_amt, b_my)
            )

    # Add active budgets for user 1 for current month if none exist
    now = datetime.now()
    cur_my = now.strftime('%Y-%m')
    cursor.execute("SELECT COUNT(*) as count FROM budgets WHERE user_id = 1 AND month_year = ?", (cur_my,))
    if cursor.fetchone()['count'] == 0:
        cursor.execute("INSERT OR IGNORE INTO budgets (user_id, category_id, amount_limit, month_year) VALUES (1, 6, 4000000.0, ?)", (cur_my,)) # Ăn uống
        cursor.execute("INSERT OR IGNORE INTO budgets (user_id, category_id, amount_limit, month_year) VALUES (1, 11, 2500000.0, ?)", (cur_my,)) # Hóa đơn
        cursor.execute("INSERT OR IGNORE INTO budgets (user_id, category_id, amount_limit, month_year) VALUES (1, 8, 1500000.0, ?)", (cur_my,)) # Mua sắm
        cursor.execute("INSERT OR IGNORE INTO budgets (user_id, category_id, amount_limit, month_year) VALUES (1, 7, 800000.0, ?)", (cur_my,)) # Đi lại

    # 6. Import Transactions
    if 'transactions' in parsed:
        t_tx = parsed['transactions']
        col_idx = {col: i for i, col in enumerate(t_tx['cols'])}
        for r in t_tx['rows']:
            tx_id = r[col_idx['id']]
            tx_uid = r[col_idx['user_id']]
            tx_date = r[col_idx['trans_date']]
            tx_amt = float(r[col_idx['amount']] or 0.0)
            tx_type = r[col_idx['type']]
            tx_cid = r[col_idx.get('category_id', -1)] if 'category_id' in col_idx else None
            tx_wid = r[col_idx.get('wallet_id', -1)] if 'wallet_id' in col_idx else None
            tx_to_wid = r[col_idx.get('to_wallet_id', -1)] if 'to_wallet_id' in col_idx else None
            tx_note = r[col_idx.get('note', -1)] if 'note' in col_idx else ''
            tx_created = r[col_idx.get('created_at', -1)] if 'created_at' in col_idx else None

            cursor.execute(
                """
                INSERT INTO transactions (id, user_id, trans_date, amount, type, category_id, wallet_id, to_wallet_id, note, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (tx_id, tx_uid, tx_date, tx_amt, tx_type, tx_cid, tx_wid, tx_to_wid, tx_note, tx_created)
            )

    cursor.execute("PRAGMA foreign_keys = ON")
    conn.commit()
    print("[OK] Successfully integrated all data from SQL dump into moneyflow.db!")

def seed_fallback_data(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE username = ?", ('admin',))
    user = cursor.fetchone()
    if not user:
        hashed_pwd = generate_password_hash('123456')
        cursor.execute(
            "INSERT INTO users (fullname, username, password_hash, email) VALUES (?, ?, ?, ?)",
            ('Nam Nguyen', 'admin', hashed_pwd, 'nhikkobiet12@gmail.com')
        )
    conn.commit()

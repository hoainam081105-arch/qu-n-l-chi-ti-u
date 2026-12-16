import re
import os
import sqlite3

def clean_val(v):
    v = v.strip()
    if v.upper() == 'NULL':
        return None
    if (v.startswith("'") and v.endswith("'")) or (v.startswith('"') and v.endswith('"')):
        unquoted = v[1:-1]
        # unescape \' and \" and \\
        unquoted = unquoted.replace(r"\'", "'").replace(r'\"', '"').replace(r'\\', '\\')
        return unquoted
    try:
        if '.' in v:
            return float(v)
        return int(v)
    except ValueError:
        return v

def parse_sql_inserts(sql_text):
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
                        curr_row.append(clean_val(val_str))
                        curr_val = []
                    elif ch == ')':
                        val_str = ''.join(curr_val)
                        curr_row.append(clean_val(val_str))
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

if __name__ == '__main__':
    sql_path = r'd:\quan ly chi tieu\config\if0_42706526_moneyflow.sql'
    with open(sql_path, 'r', encoding='utf-8') as f:
        sql_text = f.read()
    
    parsed = parse_sql_inserts(sql_text)
    for table, content in parsed.items():
        print(f"Table '{table}': {len(content['rows'])} rows, cols: {content['cols']}")

import os
import json
import calendar
import io
import csv
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_file
from config.db import init_db, get_db
from includes.functions import (
    calculate_sum_from_text,
    format_currency,
    require_login,
    get_time_greeting,
    is_income,
    is_expense
)
from actions.auth_actions import handle_register, handle_login, handle_logout
from actions.transaction_actions import (
    handle_add_transaction,
    handle_edit_transaction,
    handle_delete_transaction,
    handle_transfer_wallet,
    handle_reset_all
)
from actions.wallet_actions import handle_add_wallet, handle_audit_wallets, handle_deposit_wallet
from actions.category_actions import handle_add_category, handle_delete_category
from actions.budget_actions import handle_save_budget
from actions.goal_actions import (
    handle_add_goal,
    handle_edit_goal,
    handle_add_goal_fund,
    handle_withdraw_goal,
    handle_complete_goal,
    handle_delete_goal,
    handle_reopen_goal
)

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'moneyflow_super_secret_key_2026_fintech')

# Register Jinja filters
@app.template_filter('currency')
def currency_filter(amount):
    return format_currency(amount)

@app.template_filter('is_income')
def is_income_filter(val):
    return is_income(val)

@app.template_filter('is_expense')
def is_expense_filter(val):
    return is_expense(val)

@app.context_processor
def inject_global_vars():
    fullname = session.get('fullname', 'Bạn')
    now = datetime.now()
    user_id = session.get('user_id')
    global_wallets = []
    global_categories = []
    if user_id:
        try:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM wallets WHERE user_id = ? ORDER BY id ASC", (user_id,))
            global_wallets = cursor.fetchall()
            cursor.execute("SELECT * FROM categories WHERE user_id = ? OR user_id IS NULL ORDER BY type DESC, category_name ASC", (user_id,))
            global_categories = cursor.fetchall()
            conn.close()
        except Exception:
            pass

    return {
        'current_user_fullname': fullname,
        'greeting': get_time_greeting(fullname),
        'current_month_str': f"Tháng {now.month}/{now.year}",
        'current_year': now.year,
        'current_month': now.month,
        'today_str': now.strftime('%Y-%m-%d'),
        'user_logged_in': 'user_id' in session,
        'global_wallets': global_wallets,
        'global_categories': global_categories
    }

# ==========================================
# CENTRAL ACTION ROUTER (/actions)
# ==========================================
@app.route('/actions', methods=['GET', 'POST'])
def actions_router():
    """
    Toàn bộ form POST/GET gửi về bộ định tuyến trung tâm (/actions)
    và phân luồng về các file xử lý nghiệp vụ riêng biệt.
    """
    action = request.values.get('action', '').strip()

    # Support shorthand delete: GET /actions?delete=123
    if 'delete' in request.args and not action:
        action = 'delete_transaction'

    if action == 'register':
        return handle_register(request)
    elif action == 'login':
        return handle_login(request)
    elif action == 'logout':
        return handle_logout(request)
    elif action == 'add_transaction':
        return handle_add_transaction(request)
    elif action == 'edit_transaction':
        return handle_edit_transaction(request)
    elif action == 'delete_transaction':
        return handle_delete_transaction(request)
    elif action == 'transfer_wallet':
        return handle_transfer_wallet(request)
    elif action == 'reset_all':
        return handle_reset_all(request)
    elif action == 'add_wallet':
        return handle_add_wallet(request)
    elif action == 'deposit_wallet':
        return handle_deposit_wallet(request)
    elif action == 'audit_wallets':
        return handle_audit_wallets(request)
    elif action == 'add_category':
        return handle_add_category(request)
    elif action == 'delete_category':
        return handle_delete_category(request)
    elif action == 'save_budget':
        return handle_save_budget(request)
    elif action == 'add_goal':
        return handle_add_goal(request)
    elif action == 'edit_goal':
        return handle_edit_goal(request)
    elif action == 'add_goal_fund':
        return handle_add_goal_fund(request)
    elif action == 'withdraw_goal':
        return handle_withdraw_goal(request)
    elif action == 'complete_goal':
        return handle_complete_goal(request)
    elif action == 'delete_goal':
        return handle_delete_goal(request)
    elif action == 'reopen_goal':
        return handle_reopen_goal(request)
    else:
        flash('Hành động không hợp lệ hoặc không được hỗ trợ.', 'danger')
        return redirect(request.referrer or url_for('index'))

# ==========================================
# PAGE ROUTES
# ==========================================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('index'))
    if request.method == 'POST':
        return handle_login(request)
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('index'))
    if request.method == 'POST':
        return handle_register(request)
    return render_template('register.html')

@app.route('/logout')
def logout():
    return handle_logout(request)

@app.route('/')
@require_login
def index():
    user_id = session.get('user_id')
    conn = get_db()
    cursor = conn.cursor()

    # 1. Wallets
    cursor.execute("SELECT * FROM wallets WHERE user_id = ? ORDER BY id ASC", (user_id,))
    wallets = cursor.fetchall()
    total_balance = sum(float(w['balance'] or 0.0) for w in wallets)

    # 2. Categories
    cursor.execute("SELECT * FROM categories WHERE user_id = ? OR user_id IS NULL ORDER BY category_name ASC", (user_id,))
    categories = cursor.fetchall()

    # 3. All non-audit transactions for current user:
    # WHERE user_id = ? AND (note NOT LIKE '%[SYSTEM_AUDIT]%' OR note IS NULL) ORDER BY trans_date DESC, id DESC
    cursor.execute(
        """
        SELECT t.*, c.category_name, c.icon as category_icon, w.wallet_name, w.color as wallet_color
        FROM transactions t
        LEFT JOIN categories c ON t.category_id = c.id
        LEFT JOIN wallets w ON t.wallet_id = w.id
        WHERE t.user_id = ? AND (t.note NOT LIKE '%[SYSTEM_AUDIT]%' OR t.note IS NULL)
        ORDER BY t.trans_date DESC, t.id DESC
        """,
        (user_id,)
    )
    transactions = cursor.fetchall()

    # Calculate month statistics
    now = datetime.now()
    cur_month_prefix = now.strftime('%Y-%m')

    month_income = 0.0
    month_expense = 0.0
    category_expenses = {}

    for tx in transactions:
        t_date = tx['trans_date'] or ''
        amt = float(tx['amount'] or 0.0)
        t_type = tx['type']

        if t_date.startswith(cur_month_prefix):
            if is_income(t_type):
                month_income += amt
            elif is_expense(t_type):
                month_expense += amt
                cat_name = tx['category_name'] or 'Khác'
                cat_icon = tx['category_icon'] or 'fa-layer-group'
                if cat_name not in category_expenses:
                    category_expenses[cat_name] = {'amount': 0.0, 'icon': cat_icon}
                category_expenses[cat_name]['amount'] += amt

    # Net savings & rate
    net_savings = month_income - month_expense
    savings_rate = round((net_savings / month_income * 100), 1) if month_income > 0 else 0.0

    # Total budget limit for this month
    cursor.execute("SELECT SUM(amount_limit) as total_limit FROM budgets WHERE user_id = ? AND month_year = ?", (user_id, cur_month_prefix))
    b_row = cursor.fetchone()
    total_budget_limit = float(b_row['total_limit'] or 0.0) if b_row and b_row['total_limit'] else 0.0

    # Spending progress vs total budget
    budget_used_percent = min(100.0, round((month_expense / total_budget_limit * 100), 1)) if total_budget_limit > 0 else 0.0
    remaining_budget = max(0.0, total_budget_limit - month_expense) if total_budget_limit > 0 else 0.0

    # Estimated monthly income target (can be total budget + desired savings or 1.25x income)
    income_target = max(month_income, total_budget_limit * 1.3, 20000000.0)
    income_progress = min(100.0, round((month_income / income_target * 100), 1)) if income_target > 0 else 0.0

    # SMART Insight Generation
    smart_insights = []
    if savings_rate >= 30.0:
        smart_insights.append({
            'type': 'success',
            'icon': 'fa-circle-check',
            'title': 'Khen ngợi tỷ lệ tích lũy xuất sắc!',
            'desc': f'Tỷ lệ tiết kiệm tháng này đạt {savings_rate}%, vượt tiêu chuẩn vàng 20-30%. Hãy tiếp tục duy trì để sớm đạt mục tiêu tự do tài chính!'
        })
    elif month_income > 0 and savings_rate < 15.0:
        smart_insights.append({
            'type': 'warning',
            'icon': 'fa-triangle-exclamation',
            'title': 'Tỷ lệ tiết kiệm đang ở mức thấp',
            'desc': f'Bạn chỉ đang giữ lại {savings_rate}% thu nhập. Khuyến nghị áp dụng quy tắc 50/30/20 (50% Thiết yếu, 30% Sở thích, 20% Tiết kiệm).'
        })

    # Category budget overspend checks
    cursor.execute(
        """
        SELECT b.amount_limit, c.category_name
        FROM budgets b
        JOIN categories c ON b.category_id = c.id
        WHERE b.user_id = ? AND b.month_year = ?
        """,
        (user_id, cur_month_prefix)
    )
    budget_items = cursor.fetchall()
    for bi in budget_items:
        c_name = bi['category_name']
        c_limit = float(bi['amount_limit'] or 0.0)
        c_spent = category_expenses.get(c_name, {}).get('amount', 0.0)
        if c_spent > c_limit:
            smart_insights.append({
                'type': 'danger',
                'icon': 'fa-circle-exclamation',
                'title': f'Cảnh báo vượt ngân sách [{c_name}]',
                'desc': f'Bạn đã chi {c_spent:,.0f} ₫ / hạn mức {c_limit:,.0f} ₫ (vượt {(c_spent - c_limit):,.0f} ₫). Nên điều chỉnh lại các khoản chi sắp tới.'
            })

    if not smart_insights:
        smart_insights.append({
            'type': 'info',
            'icon': 'fa-lightbulb',
            'title': 'Quy tắc quản lý dòng tiền 50/30/20',
            'desc': 'Hãy dành tối đa 50% cho nhu cầu thiết yếu, 30% cho phong cách sống và ít nhất 20% dòng tiền chuyển vào Quỹ mục tiêu.'
        })

    # Top 5 expense categories
    sorted_cats = sorted(category_expenses.items(), key=lambda item: item[1]['amount'], reverse=True)[:5]
    top_categories = []
    for cat_name, data in sorted_cats:
        c_pct = round((data['amount'] / month_expense * 100), 1) if month_expense > 0 else 0.0
        top_categories.append({
            'name': cat_name,
            'amount': data['amount'],
            'percent': c_pct,
            'icon': data['icon']
        })

    # Weekly Cash Flow Data (Mon - Sun of current week)
    today = now.date()
    # Monday of this week
    monday = today - timedelta(days=today.weekday())
    week_days = []
    week_incomes = []
    week_expenses = []

    day_names = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN']
    for i in range(7):
        d = monday + timedelta(days=i)
        d_str = d.strftime('%Y-%m-%d')
        week_days.append(day_names[i])

        d_inc = 0.0
        d_exp = 0.0
        for tx in transactions:
            if tx['trans_date'] == d_str:
                if is_income(tx['type']):
                    d_inc += float(tx['amount'] or 0.0)
                elif is_expense(tx['type']):
                    d_exp += float(tx['amount'] or 0.0)
        week_incomes.append(d_inc)
        week_expenses.append(d_exp)

    # Calendar metrics for daily average & month-end projections
    cur_day = now.day
    days_in_month = calendar.monthrange(now.year, now.month)[1]
    days_remaining = max(0, days_in_month - cur_day)
    month_progress_pct = round((cur_day / days_in_month) * 100, 1)

    daily_avg_expense = round(month_expense / cur_day, 0) if cur_day > 0 else 0.0
    projected_month_expense = round(daily_avg_expense * days_in_month, 0)
    projected_vs_budget_diff = (total_budget_limit - projected_month_expense) if total_budget_limit > 0 else 0.0

    # Financial Health Score (0 - 100)
    score = 100
    if savings_rate >= 30.0:
        pass
    elif savings_rate >= 15.0:
        score -= 10
    elif savings_rate >= 0.0:
        score -= 25
    else:
        score -= 40

    if total_budget_limit > 0:
        if budget_used_percent > (month_progress_pct + 15):
            score -= 15
        elif budget_used_percent > 100.0:
            score -= 25

    health_score = int(max(25, min(100, score)))
    if health_score >= 85:
        health_status = 'Xuất sắc'
        health_color = '#0ecb81'
        health_grade = 'A+'
        health_tip = 'Kỷ luật tài chính tuyệt vời! Bạn đang kiểm soát ngân sách rất vững vàng.'
    elif health_score >= 70:
        health_status = 'Tốt'
        health_color = '#2962ff'
        health_grade = 'B+'
        health_tip = 'Dòng tiền duy trì ổn định. Hãy tiếp tục tăng cường tỷ trọng tích lũy.'
    elif health_score >= 50:
        health_status = 'Cân bằng'
        health_color = '#f59e0b'
        health_grade = 'C'
        health_tip = 'Tốc độ chi tiêu đang tiệm cận trần an toàn. Cần cân nhắc các khoản phát sinh.'
    else:
        health_status = 'Báo động'
        health_color = '#f6465d'
        health_grade = 'D'
        health_tip = 'Chi tiêu đang vượt quá ngưỡng an toàn. Khuyến nghị rà soát và cắt giảm ngay!'

    # Accurate 6 calendar months:
    cur_year = now.year
    cur_month = now.month
    month_names = []
    month_incomes = []
    month_expenses = []
    month_nets = []

    for i in range(5, -1, -1):
        m = cur_month - i
        y = cur_year
        while m <= 0:
            m += 12
            y -= 1
        m_prefix = f"{y:04d}-{m:02d}"
        month_names.append(f"T{m}/{str(y)[-2:]}")

        m_inc = 0.0
        m_exp = 0.0
        for tx in transactions:
            t_date = tx['trans_date'] or ''
            if t_date.startswith(m_prefix):
                if is_income(tx['type']):
                    m_inc += float(tx['amount'] or 0.0)
                elif is_expense(tx['type']):
                    m_exp += float(tx['amount'] or 0.0)
        month_incomes.append(m_inc)
        month_expenses.append(m_exp)
        month_nets.append(m_inc - m_exp)

    # Detailed Category Matrix for current month
    category_matrix = []
    cat_count_map = {}
    for tx in transactions:
        t_date = tx['trans_date'] or ''
        if t_date.startswith(cur_month_prefix) and is_expense(tx['type']):
            cname = tx['category_name'] or 'Khác'
            cat_count_map[cname] = cat_count_map.get(cname, 0) + 1

    for cname, data in sorted(category_expenses.items(), key=lambda x: x[1]['amount'], reverse=True):
        count = cat_count_map.get(cname, 1)
        avg = round(data['amount'] / count, 0) if count > 0 else 0.0
        pct = round((data['amount'] / month_expense * 100), 1) if month_expense > 0 else 0.0
        category_matrix.append({
            'name': cname,
            'icon': data['icon'],
            'amount': data['amount'],
            'count': count,
            'avg': avg,
            'percent': pct
        })

    # Spending by Wallet for Tab 3 Doughnut Chart
    wallet_expenses_dict = {}
    for tx in transactions:
        t_date = tx['trans_date'] or ''
        if t_date.startswith(cur_month_prefix) and is_expense(tx['type']):
            wname = tx['wallet_name'] or 'Ví chính'
            wcolor = tx['wallet_color'] or '#2962ff'
            if wname not in wallet_expenses_dict:
                wallet_expenses_dict[wname] = {'amount': 0.0, 'color': wcolor}
            wallet_expenses_dict[wname]['amount'] += float(tx['amount'] or 0.0)

    wallet_chart_labels = list(wallet_expenses_dict.keys())
    wallet_chart_data = [w['amount'] for w in wallet_expenses_dict.values()]
    wallet_chart_colors = [w['color'] for w in wallet_expenses_dict.values()]

    # 5 recent transactions
    recent_transactions = transactions[:5]

    conn.close()

    return render_template(
        'index.html',
        wallets=wallets,
        categories=categories,
        transactions=transactions,
        recent_transactions=recent_transactions,
        total_balance=total_balance,
        month_income=month_income,
        month_expense=month_expense,
        net_savings=net_savings,
        savings_rate=savings_rate,
        total_budget_limit=total_budget_limit,
        budget_used_percent=budget_used_percent,
        remaining_budget=remaining_budget,
        income_progress=income_progress,
        income_target=income_target,
        smart_insights=smart_insights,
        top_categories=top_categories,
        week_days=week_days,
        week_incomes=week_incomes,
        week_expenses=week_expenses,
        month_names=month_names,
        month_incomes=month_incomes,
        month_expenses=month_expenses,
        month_nets=month_nets,
        cur_day=cur_day,
        days_in_month=days_in_month,
        days_remaining=days_remaining,
        month_progress_pct=month_progress_pct,
        daily_avg_expense=daily_avg_expense,
        projected_month_expense=projected_month_expense,
        projected_vs_budget_diff=projected_vs_budget_diff,
        health_score=health_score,
        health_status=health_status,
        health_color=health_color,
        health_grade=health_grade,
        health_tip=health_tip,
        category_matrix=category_matrix,
        wallet_chart_labels=wallet_chart_labels,
        wallet_chart_data=wallet_chart_data,
        wallet_chart_colors=wallet_chart_colors
    )

@app.route('/wallets')
@require_login
def wallets():
    user_id = session.get('user_id')
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM wallets WHERE user_id = ? ORDER BY id ASC", (user_id,))
    wallets_list = cursor.fetchall()
    total_balance = sum(float(w['balance'] or 0.0) for w in wallets_list)
    wallet_map = {w['id']: {'name': w['wallet_name'], 'icon': w['icon'], 'color': w['color']} for w in wallets_list}

    # Get categories for quick deposit modal
    cursor.execute("SELECT * FROM categories WHERE (user_id = ? OR user_id IS NULL) ORDER BY category_name ASC", (user_id,))
    categories = cursor.fetchall()

    # Get recent audit transactions (adjustments)
    cursor.execute(
        """
        SELECT * FROM transactions
        WHERE user_id = ? AND note LIKE '%(Tự đối soát%'
        ORDER BY trans_date DESC, id DESC LIMIT 5
        """,
        (user_id,)
    )
    recent_audits = cursor.fetchall()

    # Get recent snapshot records ([SYSTEM_AUDIT])
    cursor.execute(
        """
        SELECT id, trans_date, note, created_at FROM transactions
        WHERE user_id = ? AND note LIKE '[SYSTEM_AUDIT]%'
        ORDER BY id DESC LIMIT 5
        """,
        (user_id,)
    )
    raw_snapshots = cursor.fetchall()
    recent_snapshots = []
    for s in raw_snapshots:
        note = s['note'] or ''
        if '{' in note:
            try:
                json_part = note[note.index('{'):]
                snap_dict = json.loads(json_part)
                snap_total = sum(float(v) for v in snap_dict.values())
                items = []
                for wid_str, amt in snap_dict.items():
                    wid = int(wid_str) if wid_str.isdigit() else wid_str
                    w_info = wallet_map.get(wid, {'name': f'Ví #{wid}', 'icon': 'fa-wallet', 'color': '#2962ff'})
                    items.append({
                        'wallet_id': wid,
                        'wallet_name': w_info['name'],
                        'icon': w_info['icon'],
                        'color': w_info['color'],
                        'amount': float(amt)
                    })
                recent_snapshots.append({
                    'id': s['id'],
                    'trans_date': s['trans_date'],
                    'created_at': s['created_at'],
                    'total': snap_total,
                    'wallet_list': items
                })
            except Exception:
                pass

    conn.close()
    return render_template(
        'wallets.html',
        wallets=wallets_list,
        total_balance=total_balance,
        recent_audits=recent_audits,
        recent_snapshots=recent_snapshots,
        categories=categories
    )

@app.route('/budgets')
@require_login
def budgets():
    user_id = session.get('user_id')
    conn = get_db()
    cursor = conn.cursor()

    now = datetime.now()
    cur_month_year = now.strftime('%Y-%m')

    # Get all expense categories
    cursor.execute(
        """
        SELECT c.*, b.amount_limit, b.month_year
        FROM categories c
        LEFT JOIN budgets b ON c.id = b.category_id AND b.user_id = ? AND b.month_year = ?
        WHERE (c.user_id = ? OR c.user_id IS NULL) AND c.type = 'expense'
        ORDER BY c.category_name ASC
        """,
        (user_id, cur_month_year, user_id)
    )
    categories = cursor.fetchall()

    # Calculate actual spending for each category in current month
    cursor.execute(
        """
        SELECT category_id, SUM(amount) as spent
        FROM transactions
        WHERE user_id = ? AND trans_date LIKE ? AND (type = 'expense' OR type = 'Chi tiêu')
        GROUP BY category_id
        """,
        (user_id, f"{cur_month_year}%")
    )
    spending_map = {row['category_id']: float(row['spent'] or 0.0) for row in cursor.fetchall()}

    budget_items = []
    total_limit = 0.0
    total_spent = 0.0

    for cat in categories:
        cat_id = cat['id']
        spent = spending_map.get(cat_id, 0.0)
        limit = float(cat['amount_limit'] or 0.0)
        total_spent += spent
        total_limit += limit

        if limit > 0:
            percent = round((spent / limit * 100), 1)
        else:
            percent = 0.0

        # Status badge & color: Green (<80%), Yellow (80-99%), Red (>=100%)
        if percent >= 100.0:
            status = 'danger' # Red
            status_text = 'Báo động vượt hạn mức'
        elif percent >= 80.0:
            status = 'warning' # Yellow
            status_text = 'Cảnh báo sắp hết ngân sách'
        else:
            status = 'success' # Green
            status_text = 'Trong tầm kiểm soát'

        budget_items.append({
            'category_id': cat_id,
            'category_name': cat['category_name'],
            'icon': cat['icon'],
            'limit': limit,
            'spent': spent,
            'remaining': max(0.0, limit - spent),
            'overspent': max(0.0, spent - limit),
            'percent': percent,
            'status': status,
            'status_text': status_text
        })

    conn.close()
    return render_template(
        'budgets.html',
        budgets=budget_items,
        total_limit=total_limit,
        total_spent=total_spent,
        cur_month_year=cur_month_year
    )

@app.route('/goals')
@require_login
def goals():
    user_id = session.get('user_id')
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM goals WHERE user_id = ? ORDER BY status ASC, id DESC", (user_id,))
    goals_list = cursor.fetchall()

    # User wallets for funding / withdrawing / refunding
    cursor.execute("SELECT * FROM wallets WHERE user_id = ? ORDER BY id ASC", (user_id,))
    wallets = cursor.fetchall()

    # Query all transactions related to goals for history timeline
    cursor.execute(
        """
        SELECT t.*, w.wallet_name, w.color as wallet_color
        FROM transactions t
        LEFT JOIN wallets w ON t.wallet_id = w.id
        WHERE t.user_id = ? AND (t.note LIKE '%Góp quỹ:%' OR t.note LIKE '%Rút từ quỹ:%' OR t.note LIKE '%Hoàn quỹ khi xóa mục tiêu:%')
        ORDER BY t.trans_date DESC, t.id DESC
        """,
        (user_id,)
    )
    all_goal_txs = cursor.fetchall()

    # Map transactions to goals
    goal_history_map = {}
    for tx in all_goal_txs:
        note = tx['note'] or ''
        for g in goals_list:
            if g['goal_name'] in note:
                if g['id'] not in goal_history_map:
                    goal_history_map[g['id']] = []
                goal_history_map[g['id']].append({
                    'id': tx['id'],
                    'trans_date': tx['trans_date'],
                    'type': tx['type'],
                    'amount': float(tx['amount'] or 0.0),
                    'wallet_name': tx['wallet_name'] or 'Ví chính',
                    'wallet_color': tx['wallet_color'] or '#2962ff',
                    'note': tx['note']
                })
                break

    processed_goals = []
    total_saved_all = 0.0
    total_target_all = 0.0
    today_date = datetime.now().date()

    count_active = 0
    count_completed = 0
    count_overdue = 0

    for g in goals_list:
        target = float(g['target_amount'] or 0.0)
        saved = float(g['saved_amount'] or 0.0)
        total_target_all += target
        total_saved_all += saved

        pct = min(100.0, round((saved / target * 100), 1)) if target > 0 else 0.0
        remaining = max(0.0, target - saved)
        is_completed = (g['status'] == 'completed')

        # Deadline intelligence
        deadline_str = g['deadline']
        days_left = None
        time_status = None
        is_overdue = False
        monthly_needed = 0.0
        daily_needed = 0.0

        if deadline_str:
            try:
                d_date = datetime.strptime(deadline_str, '%Y-%m-%d').date()
                days_left = (d_date - today_date).days
                if days_left > 0:
                    time_status = f"Còn {days_left} ngày"
                    if remaining > 0:
                        monthly_needed = round((remaining / days_left) * 30, 0)
                        daily_needed = round(remaining / days_left, 0)
                elif days_left == 0:
                    time_status = "Hôm nay là hạn chót!"
                    monthly_needed = remaining
                    daily_needed = remaining
                else:
                    time_status = f"Đã quá hạn {abs(days_left)} ngày"
                    is_overdue = True
            except Exception:
                pass

        if is_completed:
            count_completed += 1
        else:
            count_active += 1
            if is_overdue:
                count_overdue += 1

        processed_goals.append({
            'id': g['id'],
            'goal_name': g['goal_name'],
            'target_amount': target,
            'saved_amount': saved,
            'remaining_amount': remaining,
            'percent': pct,
            'deadline': deadline_str,
            'days_left': days_left,
            'time_status': time_status,
            'is_overdue': is_overdue,
            'monthly_needed': monthly_needed,
            'daily_needed': daily_needed,
            'color': g['color'] or '#f59e0b',
            'icon': g['icon'] or 'fa-bullseye',
            'status': g['status'],
            'is_completed': is_completed,
            'can_complete': (saved >= target) and not is_completed,
            'history': goal_history_map.get(g['id'], [])
        })

    conn.close()
    return render_template(
        'goals.html',
        goals=processed_goals,
        wallets=wallets,
        total_saved_all=total_saved_all,
        total_target_all=total_target_all,
        count_all=len(goals_list),
        count_active=count_active,
        count_completed=count_completed,
        count_overdue=count_overdue
    )

@app.route('/categories')
@require_login
def categories():
    user_id = session.get('user_id')
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM categories WHERE user_id = ? OR user_id IS NULL ORDER BY type DESC, category_name ASC", (user_id,))
    cats = cursor.fetchall()
    conn.close()
    return render_template('categories.html', categories=cats)

# ==========================================
# BACKUP & DATA MANAGEMENT ROUTES
# ==========================================
@app.route('/backup')
@require_login
def backup_page():
    user_id = session.get('user_id')
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) as count FROM transactions WHERE user_id = ?", (user_id,))
    tx_count = cursor.fetchone()['count']

    cursor.execute("SELECT COUNT(*) as count FROM wallets WHERE user_id = ?", (user_id,))
    wallet_count = cursor.fetchone()['count']

    cursor.execute("SELECT COUNT(*) as count FROM categories WHERE user_id = ? OR user_id IS NULL", (user_id,))
    category_count = cursor.fetchone()['count']

    cursor.execute("SELECT COUNT(*) as count FROM budgets WHERE user_id = ?", (user_id,))
    budget_count = cursor.fetchone()['count']

    cursor.execute("SELECT COUNT(*) as count FROM goals WHERE user_id = ?", (user_id,))
    goal_count = cursor.fetchone()['count']

    db_path = os.path.join(os.path.dirname(__file__), 'moneyflow.db')
    db_size_kb = round(os.path.getsize(db_path) / 1024, 1) if os.path.exists(db_path) else 0

    conn.close()
    return render_template(
        'backup.html',
        tx_count=tx_count,
        wallet_count=wallet_count,
        category_count=category_count,
        budget_count=budget_count,
        goal_count=goal_count,
        db_size_kb=db_size_kb
    )

@app.route('/backup/download-db')
@require_login
def download_db_file():
    db_path = os.path.join(os.path.dirname(__file__), 'moneyflow.db')
    if not os.path.exists(db_path):
        flash('Tệp cơ sở dữ liệu không tồn tại.', 'danger')
        return redirect(url_for('backup_page'))
    now_str = datetime.now().strftime('%Y%m%d_%H%M%S')
    return send_file(
        db_path,
        as_attachment=True,
        download_name=f"moneyflow_backup_{now_str}.db",
        mimetype='application/x-sqlite3'
    )

@app.route('/backup/download-json')
@require_login
def download_json_backup():
    user_id = session.get('user_id')
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM wallets WHERE user_id = ?", (user_id,))
    wallets = [dict(w) for w in cursor.fetchall()]

    cursor.execute("SELECT * FROM categories WHERE user_id = ? OR user_id IS NULL", (user_id,))
    categories = [dict(c) for c in cursor.fetchall()]

    cursor.execute("SELECT * FROM transactions WHERE user_id = ?", (user_id,))
    transactions = [dict(t) for t in cursor.fetchall()]

    cursor.execute("SELECT * FROM budgets WHERE user_id = ?", (user_id,))
    budgets = [dict(b) for b in cursor.fetchall()]

    cursor.execute("SELECT * FROM goals WHERE user_id = ?", (user_id,))
    goals = [dict(g) for g in cursor.fetchall()]

    conn.close()

    backup_payload = {
        'version': '1.0',
        'app': 'MoneyFlow',
        'export_time': datetime.now().isoformat(),
        'user_id': user_id,
        'data': {
            'wallets': wallets,
            'categories': categories,
            'transactions': transactions,
            'budgets': budgets,
            'goals': goals
        }
    }

    now_str = datetime.now().strftime('%Y%m%d_%H%M%S')
    json_bytes = io.BytesIO(json.dumps(backup_payload, ensure_ascii=False, indent=2).encode('utf-8'))
    return send_file(
        json_bytes,
        as_attachment=True,
        download_name=f"moneyflow_export_{now_str}.json",
        mimetype='application/json'
    )

@app.route('/backup/download-csv')
@require_login
def download_csv_backup():
    user_id = session.get('user_id')
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT t.trans_date, t.type, c.category_name, w.wallet_name, t.amount, t.note
        FROM transactions t
        LEFT JOIN categories c ON t.category_id = c.id
        LEFT JOIN wallets w ON t.wallet_id = w.id
        WHERE t.user_id = ? AND (t.note NOT LIKE '%[SYSTEM_AUDIT]%' OR t.note IS NULL)
        ORDER BY t.trans_date DESC, t.id DESC
        """,
        (user_id,)
    )
    rows = cursor.fetchall()
    conn.close()

    output = io.StringIO()
    output.write('\ufeff')
    writer = csv.writer(output)
    writer.writerow(['Ngày', 'Loại', 'Danh mục', 'Ví tiền', 'Số tiền (VND)', 'Ghi chú'])
    for r in rows:
        type_str = 'Thu nhập' if is_income(r['type']) else 'Chi tiêu'
        writer.writerow([
            r['trans_date'],
            type_str,
            r['category_name'] or 'Khác',
            r['wallet_name'] or 'Ví chính',
            int(float(r['amount'] or 0)),
            r['note'] or ''
        ])

    now_str = datetime.now().strftime('%Y%m%d_%H%M%S')
    mem = io.BytesIO(output.getvalue().encode('utf-8'))
    return send_file(
        mem,
        as_attachment=True,
        download_name=f"moneyflow_giaodich_{now_str}.csv",
        mimetype='text/csv; charset=utf-8'
    )

@app.route('/backup/restore', methods=['POST'])
@require_login
def restore_json_backup():
    user_id = session.get('user_id')
    file = request.files.get('backup_file')
    if not file or not file.filename.endswith('.json'):
        flash('Vui lòng chọn tệp định dạng .json hợp lệ.', 'danger')
        return redirect(url_for('backup_page'))

    try:
        content = json.load(file)
        if 'data' not in content or 'transactions' not in content['data']:
            flash('Tệp sao lưu không đúng cấu trúc của MoneyFlow.', 'danger')
            return redirect(url_for('backup_page'))

        data = content['data']
        conn = get_db()
        cursor = conn.cursor()

        imported_tx = 0
        for tx in data.get('transactions', []):
            cursor.execute(
                "SELECT id FROM transactions WHERE user_id = ? AND trans_date = ? AND amount = ? AND note = ?",
                (user_id, tx.get('trans_date'), tx.get('amount'), tx.get('note'))
            )
            if not cursor.fetchone():
                cursor.execute(
                    """
                    INSERT INTO transactions (user_id, wallet_id, category_id, type, amount, note, trans_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        user_id,
                        tx.get('wallet_id'),
                        tx.get('category_id'),
                        tx.get('type'),
                        tx.get('amount'),
                        tx.get('note'),
                        tx.get('trans_date')
                    )
                )
                imported_tx += 1

        conn.commit()
        conn.close()
        flash(f'Khôi phục thành công! Đã nạp thêm {imported_tx} giao dịch.', 'success')
    except Exception as e:
        flash(f'Lỗi khi nhập tệp sao lưu: {str(e)}', 'danger')

    return redirect(url_for('backup_page'))

if __name__ == '__main__':
    import sys
    if sys.platform == 'win32' and hasattr(sys.stdout, 'reconfigure'):
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass

    # Initialize DB on first launch
    init_db()
    print("[START] MoneyFlow Server running at http://127.0.0.1:5000")
    print("Default account: admin / 123456 (Hoai Nam)")
    app.run(debug=False, host='0.0.0.0', port=5000)

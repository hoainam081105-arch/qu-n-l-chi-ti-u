from datetime import datetime
from flask import session, redirect, url_for, flash
from config.db import get_db
from includes.functions import calculate_sum_from_text

def handle_add_goal(request):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    goal_name = request.form.get('goal_name', '').strip()
    raw_target = request.form.get('target_amount', '0')
    target_amount = calculate_sum_from_text(raw_target)
    deadline = request.form.get('deadline', '').strip() or None
    color = request.form.get('color', '#f59e0b').strip() or '#f59e0b'
    icon = request.form.get('icon', 'fa-bullseye').strip() or 'fa-bullseye'

    if not goal_name:
        flash('Vui lòng nhập tên mục tiêu/quỹ.', 'warning')
        return redirect(url_for('goals'))

    if target_amount <= 0:
        flash('Số tiền mục tiêu phải lớn hơn 0.', 'warning')
        return redirect(url_for('goals'))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO goals (user_id, goal_name, target_amount, saved_amount, deadline, color, icon, status)
        VALUES (?, ?, ?, 0.0, ?, ?, ?, 'active')
        """,
        (user_id, goal_name, target_amount, deadline, color, icon)
    )
    conn.commit()
    conn.close()

    flash(f'Đã tạo mục tiêu "{goal_name}" thành công!', 'success')
    return redirect(url_for('goals'))

def handle_edit_goal(request):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    goal_id = request.form.get('goal_id')
    goal_name = request.form.get('goal_name', '').strip()
    raw_target = request.form.get('target_amount', '0')
    target_amount = calculate_sum_from_text(raw_target)
    deadline = request.form.get('deadline', '').strip() or None
    color = request.form.get('color', '#f59e0b').strip() or '#f59e0b'
    icon = request.form.get('icon', 'fa-bullseye').strip() or 'fa-bullseye'

    if not goal_id or not goal_name or target_amount <= 0:
        flash('Dữ liệu chỉnh sửa không hợp lệ.', 'danger')
        return redirect(url_for('goals'))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM goals WHERE id = ? AND user_id = ?", (goal_id, user_id))
    goal = cursor.fetchone()

    if not goal:
        conn.close()
        flash('Không tìm thấy mục tiêu.', 'danger')
        return redirect(url_for('goals'))

    if goal['status'] == 'completed':
        conn.close()
        flash('Mục tiêu đã hoàn thành và khóa sổ, không thể chỉnh sửa.', 'warning')
        return redirect(url_for('goals'))

    cursor.execute(
        """
        UPDATE goals
        SET goal_name = ?, target_amount = ?, deadline = ?, color = ?, icon = ?
        WHERE id = ? AND user_id = ?
        """,
        (goal_name, target_amount, deadline, color, icon, goal_id, user_id)
    )
    conn.commit()
    conn.close()

    flash(f'Đã cập nhật mục tiêu "{goal_name}" thành công!', 'success')
    return redirect(url_for('goals'))

def handle_add_goal_fund(request):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    goal_id = request.form.get('goal_id')
    wallet_id = request.form.get('wallet_id')
    raw_amount = request.form.get('amount', '0')
    amount = calculate_sum_from_text(raw_amount)

    if not goal_id or not wallet_id or amount <= 0:
        flash('Vui lòng chọn ví nguồn và nhập số tiền nạp quỹ hợp lệ.', 'warning')
        return redirect(url_for('goals'))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM goals WHERE id = ? AND user_id = ?", (goal_id, user_id))
    goal = cursor.fetchone()
    if not goal:
        conn.close()
        flash('Không tìm thấy quỹ mục tiêu.', 'danger')
        return redirect(url_for('goals'))

    if goal['status'] == 'completed':
        conn.close()
        flash('Mục tiêu này đã hoàn thành và đã khóa sổ.', 'warning')
        return redirect(url_for('goals'))

    cursor.execute("SELECT * FROM wallets WHERE id = ? AND user_id = ?", (wallet_id, user_id))
    wallet = cursor.fetchone()
    if not wallet:
        conn.close()
        flash('Ví tiền không hợp lệ.', 'danger')
        return redirect(url_for('goals'))

    wallet_bal = float(wallet['balance'] or 0.0)
    if wallet_bal < amount:
        conn.close()
        flash(f'Số dư ví "{wallet["wallet_name"]}" ({wallet_bal:,.0f} ₫) không đủ để nạp {amount:,.0f} ₫.', 'danger')
        return redirect(url_for('goals'))

    # Deduct wallet balance
    new_wallet_bal = wallet_bal - amount
    cursor.execute("UPDATE wallets SET balance = ? WHERE id = ? AND user_id = ?", (new_wallet_bal, wallet_id, user_id))

    # Add to goal saved_amount
    curr_saved = float(goal['saved_amount'] or 0.0)
    new_saved = curr_saved + amount
    cursor.execute("UPDATE goals SET saved_amount = ? WHERE id = ? AND user_id = ?", (new_saved, goal_id, user_id))

    # Record expense transaction
    today = datetime.now().strftime('%Y-%m-%d')
    note = f"Góp quỹ: {goal['goal_name']}"
    cursor.execute(
        """
        INSERT INTO transactions (user_id, trans_date, amount, type, category_id, wallet_id, note)
        VALUES (?, ?, ?, 'expense', NULL, ?, ?)
        """,
        (user_id, today, amount, wallet_id, note)
    )

    conn.commit()
    conn.close()

    flash(f'Đã nạp {amount:,.0f} ₫ vào quỹ "{goal["goal_name"]}" từ ví "{wallet["wallet_name"]}".', 'success')
    return redirect(url_for('goals'))

def handle_withdraw_goal(request):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    goal_id = request.form.get('goal_id')
    dest_type = request.form.get('dest_type', 'wallet')
    raw_amount = request.form.get('amount', '0')
    amount = calculate_sum_from_text(raw_amount)

    if not goal_id or amount <= 0:
        flash('Vui lòng nhập số tiền rút hợp lệ.', 'warning')
        return redirect(url_for('goals'))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM goals WHERE id = ? AND user_id = ?", (goal_id, user_id))
    goal = cursor.fetchone()
    if not goal:
        conn.close()
        flash('Không tìm thấy quỹ nguồn.', 'danger')
        return redirect(url_for('goals'))

    if goal['status'] == 'completed':
        conn.close()
        flash('Quỹ đã hoàn thành và đã khóa sổ, không thể rút.', 'warning')
        return redirect(url_for('goals'))

    saved_amount = float(goal['saved_amount'] or 0.0)
    if saved_amount < amount:
        conn.close()
        flash(f'Số tiền đã tích lũy trong quỹ ({saved_amount:,.0f} ₫) nhỏ hơn số tiền muốn rút ({amount:,.0f} ₫).', 'danger')
        return redirect(url_for('goals'))

    today = datetime.now().strftime('%Y-%m-%d')

    if dest_type == 'wallet':
        dest_wallet_id = request.form.get('dest_wallet_id')
        cursor.execute("SELECT * FROM wallets WHERE id = ? AND user_id = ?", (dest_wallet_id, user_id))
        wallet = cursor.fetchone()
        if not wallet:
            conn.close()
            flash('Vui lòng chọn ví nhận tiền hợp lệ.', 'danger')
            return redirect(url_for('goals'))

        # Deduct from goal
        cursor.execute("UPDATE goals SET saved_amount = ? WHERE id = ? AND user_id = ?", (saved_amount - amount, goal_id, user_id))

        # Add to wallet
        new_wallet_bal = float(wallet['balance'] or 0.0) + amount
        cursor.execute("UPDATE wallets SET balance = ? WHERE id = ? AND user_id = ?", (new_wallet_bal, dest_wallet_id, user_id))

        # Record income transaction
        note = f"Rút từ quỹ: {goal['goal_name']}"
        cursor.execute(
            """
            INSERT INTO transactions (user_id, trans_date, amount, type, category_id, wallet_id, note)
            VALUES (?, ?, ?, 'income', NULL, ?, ?)
            """,
            (user_id, today, amount, dest_wallet_id, note)
        )
        flash(f'Đã rút {amount:,.0f} ₫ từ quỹ "{goal["goal_name"]}" về ví "{wallet["wallet_name"]}".', 'success')

    elif dest_type == 'goal':
        dest_goal_id = request.form.get('dest_goal_id')
        if str(dest_goal_id) == str(goal_id):
            conn.close()
            flash('Không thể chuyển sang chính quỹ này.', 'warning')
            return redirect(url_for('goals'))

        cursor.execute("SELECT * FROM goals WHERE id = ? AND user_id = ?", (dest_goal_id, user_id))
        dest_goal = cursor.fetchone()
        if not dest_goal:
            conn.close()
            flash('Không tìm thấy quỹ nhận tiền.', 'danger')
            return redirect(url_for('goals'))

        if dest_goal['status'] == 'completed':
            conn.close()
            flash('Quỹ nhận tiền đã hoàn thành và khóa sổ.', 'warning')
            return redirect(url_for('goals'))

        # Deduct from source goal
        cursor.execute("UPDATE goals SET saved_amount = ? WHERE id = ? AND user_id = ?", (saved_amount - amount, goal_id, user_id))

        # Add to dest goal
        dest_saved = float(dest_goal['saved_amount'] or 0.0) + amount
        cursor.execute("UPDATE goals SET saved_amount = ? WHERE id = ? AND user_id = ?", (dest_saved, dest_goal_id, user_id))

        flash(f'Đã chuyển {amount:,.0f} ₫ từ quỹ "{goal["goal_name"]}" sang quỹ "{dest_goal["goal_name"]}".', 'success')

    conn.commit()
    conn.close()
    return redirect(url_for('goals'))

def handle_complete_goal(request):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    goal_id = request.values.get('goal_id') or request.args.get('goal_id')
    if not goal_id:
        flash('Không tìm thấy mục tiêu.', 'danger')
        return redirect(url_for('goals'))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM goals WHERE id = ? AND user_id = ?", (goal_id, user_id))
    goal = cursor.fetchone()

    if not goal:
        conn.close()
        flash('Mục tiêu không tồn tại.', 'danger')
        return redirect(url_for('goals'))

    saved = float(goal['saved_amount'] or 0.0)
    target = float(goal['target_amount'] or 0.0)

    if saved < target:
        flash(f'Mục tiêu "{goal["goal_name"]}" chưa đạt đủ số tiền mục tiêu ({saved:,.0f} ₫ / {target:,.0f} ₫). Tiếp tục cố gắng nhé!', 'warning')
        conn.close()
        return redirect(url_for('goals'))

    cursor.execute("UPDATE goals SET status = 'completed' WHERE id = ? AND user_id = ?", (goal_id, user_id))
    conn.commit()
    conn.close()

    flash(f'🎉 Chúc mừng! Bạn đã hoàn thành xuất sắc và chốt sổ mục tiêu "{goal["goal_name"]}".', 'success')
    return redirect(url_for('goals'))

def handle_delete_goal(request):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    goal_id = request.values.get('goal_id')
    refund_wallet_id = request.values.get('refund_wallet_id')

    if not goal_id:
        flash('Không tìm thấy mục tiêu cần xóa.', 'danger')
        return redirect(url_for('goals'))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM goals WHERE id = ? AND user_id = ?", (goal_id, user_id))
    goal = cursor.fetchone()

    if not goal:
        conn.close()
        flash('Mục tiêu không tồn tại hoặc đã bị xóa.', 'danger')
        return redirect(url_for('goals'))

    saved_amount = float(goal['saved_amount'] or 0.0)
    goal_name = goal['goal_name']
    refund_msg = ""

    if saved_amount > 0:
        if not refund_wallet_id:
            cursor.execute("SELECT * FROM wallets WHERE user_id = ? ORDER BY id ASC LIMIT 1", (user_id,))
            wallet = cursor.fetchone()
        else:
            cursor.execute("SELECT * FROM wallets WHERE id = ? AND user_id = ?", (refund_wallet_id, user_id))
            wallet = cursor.fetchone()

        if wallet:
            new_bal = float(wallet['balance'] or 0.0) + saved_amount
            cursor.execute("UPDATE wallets SET balance = ? WHERE id = ? AND user_id = ?", (new_bal, wallet['id'], user_id))

            today = datetime.now().strftime('%Y-%m-%d')
            note = f"Hoàn quỹ khi xóa mục tiêu: {goal_name}"
            cursor.execute(
                """
                INSERT INTO transactions (user_id, trans_date, amount, type, category_id, wallet_id, note)
                VALUES (?, ?, ?, 'income', NULL, ?, ?)
                """,
                (user_id, today, saved_amount, wallet['id'], note)
            )
            refund_msg = f"Đã hoàn lại {saved_amount:,.0f} ₫ về ví \"{wallet['wallet_name']}\"."

    cursor.execute("DELETE FROM goals WHERE id = ? AND user_id = ?", (goal_id, user_id))
    conn.commit()
    conn.close()

    flash(f'Đã xóa mục tiêu "{goal_name}". {refund_msg}', 'success')
    return redirect(url_for('goals'))

def handle_reopen_goal(request):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    goal_id = request.values.get('goal_id')
    if not goal_id:
        flash('Không tìm thấy mục tiêu.', 'danger')
        return redirect(url_for('goals'))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM goals WHERE id = ? AND user_id = ?", (goal_id, user_id))
    goal = cursor.fetchone()

    if not goal:
        conn.close()
        flash('Mục tiêu không tồn tại.', 'danger')
        return redirect(url_for('goals'))

    cursor.execute("UPDATE goals SET status = 'active' WHERE id = ? AND user_id = ?", (goal_id, user_id))
    conn.commit()
    conn.close()

    flash(f'Đã mở lại mục tiêu "{goal["goal_name"]}". Bạn có thể tiếp tục tích lũy!', 'success')
    return redirect(url_for('goals'))


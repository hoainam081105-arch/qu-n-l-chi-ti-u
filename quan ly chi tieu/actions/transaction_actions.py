from datetime import datetime
from flask import session, redirect, url_for, flash
from config.db import get_db
from includes.functions import calculate_sum_from_text, is_income, is_expense

def handle_add_transaction(request):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    raw_amount = request.form.get('amount', '')
    amount = calculate_sum_from_text(raw_amount)

    if amount <= 0:
        flash('Số tiền giao dịch phải lớn hơn 0.', 'warning')
        return redirect(request.referrer or url_for('index'))

    raw_type = request.form.get('type', 'expense').strip().lower()
    trans_type = 'income' if is_income(raw_type) else 'expense'

    category_id = request.form.get('category_id')
    wallet_id = request.form.get('wallet_id')
    trans_date = request.form.get('trans_date', '').strip()
    if not trans_date:
        trans_date = datetime.now().strftime('%Y-%m-%d')

    note = request.form.get('note', '').strip()

    try:
        category_id = int(category_id) if category_id else None
    except ValueError:
        category_id = None

    try:
        wallet_id = int(wallet_id) if wallet_id else None
    except ValueError:
        wallet_id = None

    conn = get_db()
    cursor = conn.cursor()

    # If wallet_id provided, verify ownership and update balance
    if wallet_id:
        cursor.execute("SELECT id, balance FROM wallets WHERE id = ? AND user_id = ?", (wallet_id, user_id))
        wallet = cursor.fetchone()
        if wallet:
            current_bal = float(wallet['balance'] or 0.0)
            if trans_type == 'income':
                new_bal = current_bal + amount
            else:
                new_bal = current_bal - amount
            cursor.execute("UPDATE wallets SET balance = ? WHERE id = ? AND user_id = ?", (new_bal, wallet_id, user_id))

    cursor.execute(
        """
        INSERT INTO transactions (user_id, trans_date, amount, type, category_id, wallet_id, note)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (user_id, trans_date, amount, trans_type, category_id, wallet_id, note)
    )

    conn.commit()
    conn.close()

    type_label = "Thu nhập" if trans_type == 'income' else "Chi tiêu"
    flash(f'Đã ghi nhận giao dịch {type_label} thành công!', 'success')
    return redirect(request.referrer or url_for('index'))

def handle_edit_transaction(request):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    trans_id = request.form.get('id')
    if not trans_id:
        flash('Không tìm thấy giao dịch cần sửa.', 'danger')
        return redirect(request.referrer or url_for('index'))

    try:
        trans_id = int(trans_id)
    except ValueError:
        flash('Mã giao dịch không hợp lệ.', 'danger')
        return redirect(request.referrer or url_for('index'))

    raw_amount = request.form.get('amount', '')
    new_amount = calculate_sum_from_text(raw_amount)
    if new_amount <= 0:
        flash('Số tiền giao dịch phải lớn hơn 0.', 'warning')
        return redirect(request.referrer or url_for('index'))

    raw_type = request.form.get('type', 'expense').strip().lower()
    new_type = 'income' if is_income(raw_type) else ('transfer' if raw_type == 'transfer' else 'expense')

    category_id = request.form.get('category_id')
    new_wallet_id = request.form.get('wallet_id')
    trans_date = request.form.get('trans_date', '').strip() or datetime.now().strftime('%Y-%m-%d')
    note = request.form.get('note', '').strip()

    try:
        category_id = int(category_id) if category_id else None
    except ValueError:
        category_id = None

    try:
        new_wallet_id = int(new_wallet_id) if new_wallet_id else None
    except ValueError:
        new_wallet_id = None

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM transactions WHERE id = ? AND user_id = ?", (trans_id, user_id))
    old_tx = cursor.fetchone()
    if not old_tx:
        conn.close()
        flash('Giao dịch không tồn tại.', 'danger')
        return redirect(request.referrer or url_for('index'))

    old_wallet_id = old_tx['wallet_id']
    old_amount = float(old_tx['amount'] or 0.0)
    old_type = old_tx['type']

    # 1. Revert old transaction effect on old wallet
    if old_wallet_id:
        cursor.execute("SELECT balance FROM wallets WHERE id = ? AND user_id = ?", (old_wallet_id, user_id))
        w = cursor.fetchone()
        if w:
            curr_b = float(w['balance'] or 0.0)
            if is_income(old_type):
                curr_b -= old_amount
            elif is_expense(old_type):
                curr_b += old_amount
            cursor.execute("UPDATE wallets SET balance = ? WHERE id = ? AND user_id = ?", (curr_b, old_wallet_id, user_id))

    # 2. Apply new transaction effect on new wallet
    if new_wallet_id:
        cursor.execute("SELECT balance FROM wallets WHERE id = ? AND user_id = ?", (new_wallet_id, user_id))
        w = cursor.fetchone()
        if w:
            curr_b = float(w['balance'] or 0.0)
            if is_income(new_type):
                curr_b += new_amount
            elif is_expense(new_type):
                curr_b -= new_amount
            cursor.execute("UPDATE wallets SET balance = ? WHERE id = ? AND user_id = ?", (curr_b, new_wallet_id, user_id))

    # 3. Update transaction record
    cursor.execute(
        """
        UPDATE transactions
        SET trans_date = ?, amount = ?, type = ?, category_id = ?, wallet_id = ?, note = ?
        WHERE id = ? AND user_id = ?
        """,
        (trans_date, new_amount, new_type, category_id, new_wallet_id, note, trans_id, user_id)
    )

    conn.commit()
    conn.close()

    flash('Đã cập nhật giao dịch thành công!', 'success')
    return redirect(request.referrer or url_for('index'))

def handle_transfer_wallet(request):
    """
    Nghiệp vụ Chuyển tiền giữa các ví (Inter-wallet Transfer):
    Trừ ví nguồn (from_wallet_id) và cộng ví đích (to_wallet_id).
    """
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    from_wallet_id = request.form.get('from_wallet_id')
    to_wallet_id = request.form.get('to_wallet_id')
    raw_amount = request.form.get('amount', '0')
    amount = calculate_sum_from_text(raw_amount)
    trans_date = request.form.get('trans_date', '').strip() or datetime.now().strftime('%Y-%m-%d')
    note = request.form.get('note', '').strip()

    if not from_wallet_id or not to_wallet_id:
        flash('Vui lòng chọn ví nguồn và ví nhận tiền.', 'warning')
        return redirect(request.referrer or url_for('wallets'))

    if str(from_wallet_id) == str(to_wallet_id):
        flash('Ví nguồn và ví nhận tiền không được trùng nhau.', 'warning')
        return redirect(request.referrer or url_for('wallets'))

    if amount <= 0:
        flash('Số tiền chuyển phải lớn hơn 0.', 'warning')
        return redirect(request.referrer or url_for('wallets'))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT id, wallet_name, balance FROM wallets WHERE id = ? AND user_id = ?", (from_wallet_id, user_id))
    from_wallet = cursor.fetchone()

    cursor.execute("SELECT id, wallet_name, balance FROM wallets WHERE id = ? AND user_id = ?", (to_wallet_id, user_id))
    to_wallet = cursor.fetchone()

    if not from_wallet or not to_wallet:
        conn.close()
        flash('Ví tiền không hợp lệ hoặc không tồn tại.', 'danger')
        return redirect(request.referrer or url_for('wallets'))

    from_bal = float(from_wallet['balance'] or 0.0)
    if from_bal < amount:
        conn.close()
        flash(f'Số dư ví "{from_wallet["wallet_name"]}" ({from_bal:,.0f} ₫) không đủ để chuyển {amount:,.0f} ₫.', 'danger')
        return redirect(request.referrer or url_for('wallets'))

    # Deduct source wallet
    cursor.execute("UPDATE wallets SET balance = ? WHERE id = ? AND user_id = ?", (from_bal - amount, from_wallet_id, user_id))

    # Credit destination wallet
    to_bal = float(to_wallet['balance'] or 0.0)
    cursor.execute("UPDATE wallets SET balance = ? WHERE id = ? AND user_id = ?", (to_bal + amount, to_wallet_id, user_id))

    # Insert transfer transaction
    transfer_note = note if note else f"Chuyển tiền: {from_wallet['wallet_name']} ➔ {to_wallet['wallet_name']}"
    cursor.execute(
        """
        INSERT INTO transactions (user_id, trans_date, amount, type, category_id, wallet_id, to_wallet_id, note)
        VALUES (?, ?, ?, 'transfer', NULL, ?, ?, ?)
        """,
        (user_id, trans_date, amount, from_wallet_id, to_wallet_id, transfer_note)
    )

    conn.commit()
    conn.close()

    flash(f'Đã chuyển {amount:,.0f} ₫ từ ví "{from_wallet["wallet_name"]}" sang "{to_wallet["wallet_name"]}" thành công!', 'success')
    return redirect(request.referrer or url_for('wallets'))

def handle_delete_transaction(request):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    trans_id = request.values.get('id') or request.args.get('delete')
    if not trans_id:
        flash('Không tìm thấy giao dịch cần xóa.', 'danger')
        return redirect(request.referrer or url_for('index'))

    try:
        trans_id = int(trans_id)
    except ValueError:
        flash('Mã giao dịch không hợp lệ.', 'danger')
        return redirect(request.referrer or url_for('index'))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM transactions WHERE id = ? AND user_id = ?", (trans_id, user_id))
    tx = cursor.fetchone()

    if not tx:
        conn.close()
        flash('Giao dịch không tồn tại hoặc bạn không có quyền xóa.', 'danger')
        return redirect(request.referrer or url_for('index'))

    wallet_id = tx['wallet_id']
    to_wallet_id = tx['to_wallet_id']
    amount = float(tx['amount'] or 0.0)
    tx_type = tx['type']

    if tx_type == 'transfer':
        # Revert transfer: refund from_wallet, subtract from to_wallet
        if wallet_id:
            cursor.execute("UPDATE wallets SET balance = balance + ? WHERE id = ? AND user_id = ?", (amount, wallet_id, user_id))
        if to_wallet_id:
            cursor.execute("UPDATE wallets SET balance = balance - ? WHERE id = ? AND user_id = ?", (amount, to_wallet_id, user_id))
    elif wallet_id:
        cursor.execute("SELECT balance FROM wallets WHERE id = ? AND user_id = ?", (wallet_id, user_id))
        wallet = cursor.fetchone()
        if wallet:
            curr_bal = float(wallet['balance'] or 0.0)
            if is_income(tx_type):
                new_bal = curr_bal - amount
            else:
                new_bal = curr_bal + amount
            cursor.execute("UPDATE wallets SET balance = ? WHERE id = ? AND user_id = ?", (new_bal, wallet_id, user_id))

    cursor.execute("DELETE FROM transactions WHERE id = ? AND user_id = ?", (trans_id, user_id))
    conn.commit()
    conn.close()

    flash('Đã xóa giao dịch và hoàn nguyên số dư ví thành công.', 'info')
    return redirect(request.referrer or url_for('index'))

def handle_reset_all(request):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    conn = get_db()
    cursor = conn.cursor()

    # Clear all user transactions, budgets, goals
    cursor.execute("DELETE FROM transactions WHERE user_id = ?", (user_id,))
    cursor.execute("DELETE FROM budgets WHERE user_id = ?", (user_id,))
    cursor.execute("DELETE FROM goals WHERE user_id = ?", (user_id,))

    # Reset wallet balances to 0
    cursor.execute("UPDATE wallets SET balance = 0.0 WHERE user_id = ?", (user_id,))

    conn.commit()
    conn.close()

    flash('Đã thiết lập lại toàn bộ giao dịch, ngân sách và mục tiêu về trạng thái ban đầu.', 'warning')
    return redirect(url_for('index'))

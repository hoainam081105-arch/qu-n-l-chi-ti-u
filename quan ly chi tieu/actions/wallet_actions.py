import json
from datetime import datetime
from flask import session, redirect, url_for, flash
from config.db import get_db
from includes.functions import calculate_sum_from_text

def handle_add_wallet(request):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    wallet_name = request.form.get('wallet_name', '').strip()
    raw_balance = request.form.get('balance', '0')
    balance = calculate_sum_from_text(raw_balance)
    icon = request.form.get('icon', 'fa-wallet').strip() or 'fa-wallet'
    color = request.form.get('color', '#2962ff').strip() or '#2962ff'

    if not wallet_name:
        flash('Vui lòng nhập tên ví.', 'warning')
        return redirect(url_for('wallets'))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO wallets (user_id, wallet_name, balance, icon, color) VALUES (?, ?, ?, ?, ?)",
        (user_id, wallet_name, balance, icon, color)
    )
    conn.commit()
    conn.close()

    flash(f'Đã tạo ví "{wallet_name}" thành công!', 'success')
    return redirect(url_for('wallets'))

def handle_deposit_wallet(request):
    """
    Nghiệp vụ Nạp tiền / Nhập tiền nhanh vào ví:
    Cộng số dư vào ví và ghi 1 giao dịch Thu nhập (income).
    """
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    wallet_id = request.form.get('wallet_id')
    raw_amount = request.form.get('amount', '0')
    amount = calculate_sum_from_text(raw_amount)
    category_id = request.form.get('category_id')
    note = request.form.get('note', '').strip() or 'Nạp tiền vào ví'
    trans_date = request.form.get('trans_date', '').strip() or datetime.now().strftime('%Y-%m-%d')

    if not wallet_id or amount <= 0:
        flash('Vui lòng chọn ví và nhập số tiền nạp hợp lệ (> 0).', 'warning')
        return redirect(request.referrer or url_for('wallets'))

    try:
        wallet_id = int(wallet_id)
        category_id = int(category_id) if category_id else None
    except ValueError:
        flash('Dữ liệu không hợp lệ.', 'danger')
        return redirect(request.referrer or url_for('wallets'))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT id, wallet_name, balance FROM wallets WHERE id = ? AND user_id = ?", (wallet_id, user_id))
    wallet = cursor.fetchone()

    if not wallet:
        conn.close()
        flash('Ví tiền không tồn tại.', 'danger')
        return redirect(request.referrer or url_for('wallets'))

    new_bal = float(wallet['balance'] or 0.0) + amount
    cursor.execute("UPDATE wallets SET balance = ? WHERE id = ? AND user_id = ?", (new_bal, wallet_id, user_id))

    cursor.execute(
        """
        INSERT INTO transactions (user_id, trans_date, amount, type, category_id, wallet_id, note)
        VALUES (?, ?, ?, 'income', ?, ?, ?)
        """,
        (user_id, trans_date, amount, category_id, wallet_id, note)
    )

    conn.commit()
    conn.close()

    flash(f'Đã nạp thành công {amount:,.0f} ₫ vào ví "{wallet["wallet_name"]}".', 'success')
    return redirect(request.referrer or url_for('wallets'))

def handle_audit_wallets(request):
    """
    Nghiệp vụ Kiểm Kê & Chốt Sổ (Tự đối soát số dư & Lưu ảnh thực tế):
    - Nhập số tiền hiện có. Hệ thống sẽ tự đối soát.
    - Nếu thực tế < hệ thống: Cập nhật balance và tạo giao dịch 'expense' "Chi tiêu quên ghi (Tự đối soát: [tên ví])".
    - Nếu thực tế > hệ thống: Cập nhật balance và tạo giao dịch 'income' "Tiền dư (Tự đối soát: [tên ví])".
    - Chụp ảnh lại số dư tất cả các ví dạng JSON: [SYSTEM_AUDIT] {"id": balance, ...}
      và lưu vĩnh viễn vào lịch sử ngày hôm nay.
    """
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT id, wallet_name, balance FROM wallets WHERE user_id = ? ORDER BY id ASC", (user_id,))
    wallets = cursor.fetchall()

    today = datetime.now().strftime('%Y-%m-%d')
    adjusted_count = 0
    snapshot = {}

    for w in wallets:
        w_id = w['id']
        w_name = w['wallet_name']
        curr_bal = float(w['balance'] or 0.0)

        input_key = f"actual_balance_{w_id}"
        if input_key in request.form and request.form[input_key].strip() != "":
            raw_input = request.form[input_key]
            actual_bal = calculate_sum_from_text(raw_input)
        else:
            actual_bal = curr_bal

        diff = round(actual_bal - curr_bal, 2)
        if diff < -0.01:
            # Chi tiêu quên ghi
            expense_amount = abs(diff)
            cursor.execute("UPDATE wallets SET balance = ? WHERE id = ? AND user_id = ?", (actual_bal, w_id, user_id))
            cursor.execute(
                """
                INSERT INTO transactions (user_id, trans_date, amount, type, category_id, wallet_id, note)
                VALUES (?, ?, ?, 'expense', NULL, ?, ?)
                """,
                (user_id, today, expense_amount, w_id, f"Chi tiêu quên ghi (Tự đối soát: {w_name})")
            )
            adjusted_count += 1
        elif diff > 0.01:
            # Tiền dư
            income_amount = diff
            cursor.execute("UPDATE wallets SET balance = ? WHERE id = ? AND user_id = ?", (actual_bal, w_id, user_id))
            cursor.execute(
                """
                INSERT INTO transactions (user_id, trans_date, amount, type, category_id, wallet_id, note)
                VALUES (?, ?, ?, 'income', NULL, ?, ?)
                """,
                (user_id, today, income_amount, w_id, f"Tiền dư (Tự đối soát: {w_name})")
            )
            adjusted_count += 1

        snapshot[str(w_id)] = int(round(actual_bal))

    # Ghi nhận Snapshot chụp ảnh số dư vĩnh viễn vào hệ thống
    snapshot_json = json.dumps(snapshot, separators=(',', ':'))
    snapshot_note = f"[SYSTEM_AUDIT] {snapshot_json}"
    first_wallet_id = wallets[0]['id'] if wallets else None

    cursor.execute(
        """
        INSERT INTO transactions (user_id, trans_date, amount, type, category_id, wallet_id, note)
        VALUES (?, ?, 0.0, 'transfer', NULL, ?, ?)
        """,
        (user_id, today, first_wallet_id, snapshot_note)
    )

    conn.commit()
    conn.close()

    if adjusted_count > 0:
        flash(f'Đã chốt sổ và lưu ảnh thực tế thành công! Đã cân đối số dư cho {adjusted_count} ví.', 'success')
    else:
        flash('Đã chốt sổ và chụp ảnh số dư thành công! Sổ sách đã cân bằng hoàn toàn.', 'success')

    return redirect(url_for('wallets'))

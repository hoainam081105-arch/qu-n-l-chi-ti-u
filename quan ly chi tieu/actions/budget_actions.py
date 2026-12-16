from datetime import datetime
from flask import session, redirect, url_for, flash
from config.db import get_db
from includes.functions import calculate_sum_from_text

def handle_save_budget(request):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    category_id = request.form.get('category_id')
    raw_amount = request.form.get('amount_limit', '0')
    amount_limit = calculate_sum_from_text(raw_amount)
    month_year = request.form.get('month_year', '').strip()

    if not month_year:
        month_year = datetime.now().strftime('%Y-%m')

    if not category_id:
        flash('Vui lòng chọn danh mục để đặt ngân sách.', 'warning')
        return redirect(url_for('budgets'))

    try:
        category_id = int(category_id)
    except ValueError:
        flash('Danh mục không hợp lệ.', 'danger')
        return redirect(url_for('budgets'))

    if amount_limit <= 0:
        flash('Hạn mức ngân sách phải lớn hơn 0.', 'warning')
        return redirect(url_for('budgets'))

    conn = get_db()
    cursor = conn.cursor()

    # Insert or replace budget for this category and month_year
    cursor.execute(
        """
        INSERT INTO budgets (user_id, category_id, amount_limit, month_year)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(user_id, category_id, month_year)
        DO UPDATE SET amount_limit = excluded.amount_limit
        """,
        (user_id, category_id, amount_limit, month_year)
    )

    conn.commit()
    conn.close()

    flash(f'Đã cập nhật ngân sách cho tháng {month_year} thành công!', 'success')
    return redirect(url_for('budgets'))

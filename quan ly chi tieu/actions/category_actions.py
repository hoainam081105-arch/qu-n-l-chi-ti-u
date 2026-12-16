from flask import session, redirect, url_for, flash
from config.db import get_db

def handle_add_category(request):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    category_name = request.form.get('category_name', '').strip()
    raw_type = request.form.get('type', 'expense').strip().lower()
    cat_type = 'income' if raw_type in ['income', 'thu'] else 'expense'
    icon = request.form.get('icon', 'fa-tag').strip() or 'fa-tag'
    color = request.form.get('color', '#64748b').strip() or '#64748b'

    if not category_name:
        flash('Vui lòng nhập tên danh mục.', 'warning')
        return redirect(request.referrer or url_for('index'))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO categories (user_id, category_name, type, icon, color)
        VALUES (?, ?, ?, ?, ?)
        """,
        (user_id, category_name, cat_type, icon, color)
    )

    conn.commit()
    conn.close()

    type_name = "Thu nhập" if cat_type == 'income' else "Chi tiêu"
    flash(f'Đã thêm danh mục {type_name} "{category_name}" thành công!', 'success')
    return redirect(request.referrer or url_for('index'))

def handle_delete_category(request):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    cat_id = request.values.get('category_id') or request.values.get('id')
    if not cat_id:
        flash('Không tìm thấy danh mục cần xóa.', 'danger')
        return redirect(request.referrer or url_for('index'))

    try:
        cat_id = int(cat_id)
    except ValueError:
        flash('Mã danh mục không hợp lệ.', 'danger')
        return redirect(request.referrer or url_for('index'))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM categories WHERE id = ?", (cat_id,))
    cat = cursor.fetchone()

    if not cat:
        conn.close()
        flash('Danh mục không tồn tại.', 'danger')
        return redirect(request.referrer or url_for('index'))

    if cat['user_id'] is None:
        conn.close()
        flash('Đây là danh mục hệ thống mặc định, không thể xóa.', 'warning')
        return redirect(request.referrer or url_for('index'))

    if cat['user_id'] != user_id:
        conn.close()
        flash('Bạn không có quyền xóa danh mục này.', 'danger')
        return redirect(request.referrer or url_for('index'))

    # Detach transactions from this category instead of deleting transactions
    cursor.execute("UPDATE transactions SET category_id = NULL WHERE category_id = ? AND user_id = ?", (cat_id, user_id))
    cursor.execute("DELETE FROM budgets WHERE category_id = ? AND user_id = ?", (cat_id, user_id))
    cursor.execute("DELETE FROM categories WHERE id = ? AND user_id = ?", (cat_id, user_id))

    conn.commit()
    conn.close()

    flash(f'Đã xóa danh mục "{cat["category_name"]}" thành công.', 'info')
    return redirect(request.referrer or url_for('index'))

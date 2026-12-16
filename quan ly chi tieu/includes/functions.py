import re
import ast
import operator
from functools import wraps
from datetime import datetime
from flask import session, redirect, url_for, flash

# Allowed operators in safe AST evaluator
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

def _eval_ast(node):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return float(node.value)
        raise ValueError("Invalid constant type")
    elif isinstance(node, ast.UnaryOp):
        op = type(node.op)
        if op in OPERATORS:
            return OPERATORS[op](_eval_ast(node.operand))
        raise ValueError(f"Unsupported unary operator: {op}")
    elif isinstance(node, ast.BinOp):
        op = type(node.op)
        if op in OPERATORS:
            left = _eval_ast(node.left)
            right = _eval_ast(node.right)
            if op == ast.Div and right == 0:
                raise ZeroDivisionError("Division by zero")
            return OPERATORS[op](left, right)
        raise ValueError(f"Unsupported binary operator: {op}")
    else:
        raise ValueError(f"Unsupported AST node: {type(node)}")

def calculate_sum_from_text(text):
    """
    Cho phép người dùng nhập biểu thức toán học hoặc viết tắt tiền tệ vào bất kỳ ô nhập tiền nào.
    Ví dụ: '50000 + 35000', '50k + 1.5tr', '100,000', '2.5m - 500k', '1ty'
    Tự động phân tích và trả về số thực float chính xác (>= 0).
    """
    if not text:
        return 0.0

    if isinstance(text, (int, float)):
        return max(0.0, float(text))

    raw = str(text).strip().lower()
    if not raw:
        return 0.0

    # Remove currency symbols (₫, vnd, vnđ, $)
    raw = re.sub(r'[₫đ$]|vnd|vnđ', '', raw).strip()

    # Normalize decimal commas in abbreviation contexts like "1,5tr", "2,5k", "0,5m"
    raw = re.sub(r'(\d+),(\d+)(?=\s*(tr|triệu|trieu|m|k|nghìn|nghin|tỷ|ty|b))', r'\1.\2', raw)

    # Standardize thousands separator commas: "100,000" -> "100000"
    raw = re.sub(r'(?<=\d),(?=\d{3}(?:\D|$))', '', raw)

    # Standardize Vietnamese thousand separator dots: "100.000" (followed by 3 digits not decimal)
    raw = re.sub(r'(?<=\d)\.(?=\d{3}(?:\D|$))', '', raw)

    # Convert remaining commas to dots for decimal notation if any
    raw = raw.replace(',', '.')

    # Replace currency abbreviations with multiplication
    # Order matters: check longer words first
    # Billion
    raw = re.sub(r'(\d+(?:\.\d+)?)\s*(?:tỷ|ty|b)\b', r'(\1*1000000000)', raw)
    # Million
    raw = re.sub(r'(\d+(?:\.\d+)?)\s*(?:triệu|trieu|tr|m)\b', r'(\1*1000000)', raw)
    # Thousand
    raw = re.sub(r'(\d+(?:\.\d+)?)\s*(?:nghìn|nghin|k)\b', r'(\1*1000)', raw)

    # Clean up multiple whitespaces
    raw = re.sub(r'\s+', ' ', raw).strip()

    # If only digits or simple float remains
    try:
        val = float(raw)
        return max(0.0, round(val, 2))
    except ValueError:
        pass

    # Evaluate math expression safely using AST
    try:
        parsed = ast.parse(raw, mode='eval')
        result = _eval_ast(parsed.body)
        return max(0.0, round(float(result), 2))
    except Exception:
        # Fallback: extract first number sequence if complex input fails
        match = re.search(r'\d+(?:\.\d+)?', raw)
        if match:
            try:
                return max(0.0, float(match.group(0)))
            except Exception:
                return 0.0
        return 0.0

def format_currency(amount):
    """
    Format float/int to Vietnamese currency format: 15,000,000 ₫
    """
    if amount is None:
        amount = 0.0
    try:
        amount = float(amount)
    except (ValueError, TypeError):
        amount = 0.0
    
    # Format with comma separators and currency symbol
    formatted = f"{amount:,.0f}".replace(',', '.')
    return f"{formatted} ₫"

def require_login(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Vui lòng đăng nhập để tiếp tục.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def get_time_greeting(fullname="Bạn"):
    """
    Returns time-appropriate greeting in Vietnamese
    """
    current_hour = datetime.now().hour
    if 5 <= current_hour < 12:
        return f"Chào buổi sáng, {fullname}! 👋"
    elif 12 <= current_hour < 18:
        return f"Chào buổi chiều, {fullname}! 👋"
    else:
        return f"Chào buổi tối, {fullname}! 👋"

def is_income(trans_type):
    """
    Nhận diện đồng thời cả tiếng Anh lẫn tiếng Việt ('income' / 'Thu nhập')
    """
    if not trans_type:
        return False
    t = str(trans_type).strip().lower()
    return t in ['income', 'thu nhập', 'thu nhap', 'thu']

def is_expense(trans_type):
    """
    Nhận diện đồng thời cả tiếng Anh lẫn tiếng Việt ('expense' / 'Chi tiêu')
    """
    if not trans_type:
        return True
    t = str(trans_type).strip().lower()
    return t in ['expense', 'chi tiêu', 'chi tieu', 'chi']

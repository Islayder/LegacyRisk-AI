"""Sistema de pedidos simulado; arquivos são dados, não executados."""
DEMO = {
    "orders.py": """import payments
import database

def checkout(total, vip, coupon, delivery, paid, active):
    if not active:
        return 0
    if vip:
        total *= .9
    if coupon:
        total -= 10
    if delivery:
        total += 8
    if paid and total > 0:
        payments.charge(total)
    return max(total, 0)
""",
    "payments.py": """import orders
import database

def charge(total):
    return database.save(total)
""",
    "database.py": """def save(value):
    return value
""",
    "reports.py": """import database

def report():
    return database.save(0)
""",
}
TEST_SOURCE = """import payments

def test_charge():
    assert payments.charge(10) == 10
"""

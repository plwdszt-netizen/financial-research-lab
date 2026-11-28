import sqlite3
from math import isclose

def statistics(prices):
    assert prices and all(p > 0 for p in prices)
    peak = prices[0]
    drawdown = 0.0
    for p in prices:
        peak = max(peak, p)
        drawdown = min(drawdown, p / peak - 1)
    return prices[-1] / prices[0] - 1, drawdown

if __name__ == '__main__':
    db = sqlite3.connect(':memory:')
    db.execute('CREATE TABLE fixture (day INTEGER PRIMARY KEY, close REAL NOT NULL)')
    db.executemany('INSERT INTO fixture VALUES (?, ?)', enumerate([100,120,90,108,120]))
    prices = [r[0] for r in db.execute('SELECT close FROM fixture ORDER BY day')]
    ret, dd = statistics(prices)
    assert isclose(ret, .2) and isclose(dd, -.25)
    print('Synthetic fixture only: return=20%, max drawdown=-25%; PASS')

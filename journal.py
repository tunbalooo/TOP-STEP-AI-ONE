import sqlite3
import datetime
import json

DB = "trades.db"

def connect():
    conn = sqlite3.connect(DB)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS trades (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        time TEXT,
        direction TEXT,
        decision TEXT,
        score INTEGER,
        r_result REAL,
        outcome TEXT
    )
    """)
    return conn

def log_signal(signal, decision):
    conn = connect()
    conn.execute(
        "INSERT INTO trades (time, direction, decision, score) VALUES (?, ?, ?, ?)",
        (
            datetime.datetime.utcnow().isoformat(),
            signal.get("direction"),
            decision["status"],
            decision.get("score", 0)
        )
    )
    conn.commit()
    conn.close()

def record_trade_result(r_value):
    conn = connect()
    outcome = "WIN" if r_value > 0 else "LOSS"
    conn.execute(
        "UPDATE trades SET r_result=?, outcome=? WHERE r_result IS NULL",
        (r_value, outcome)
    )
    conn.commit()
    conn.close()

def get_today_stats():
    conn = connect()
    rows = conn.execute(
        "SELECT r_result, outcome FROM trades WHERE time >= date('now')"
    ).fetchall()
    conn.close()

    trades = len(rows)
    losses = sum(1 for r, o in rows if o == "LOSS")
    r_net = sum(r for r, _ in rows if r is not None)

    return {
        "trades": trades,
        "losses": losses,
        "r_net": round(r_net, 2)
    }

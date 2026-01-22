import json
from journal import get_today_stats

CONFIG = json.load(open("config.json"))

def reject(reason, score=0):
    return {
        "status": "REJECT",
        "reason": reason,
        "score": score
    }

def approve(plan, score):
    return {
        "status": "APPROVE",
        "score": score,
        "plan": plan
    }

def evaluate_signal(signal):
    if not signal:
        return reject("Empty signal")

    direction = signal.get("direction", "").upper()
    setup = signal.get("setup", "")
    notes = signal.get("notes", "").lower()

    if direction not in ["BUY", "SELL"]:
        return reject("Invalid direction")

    stats = get_today_stats()

    if stats["trades"] >= CONFIG["max_trades_per_day"]:
        return reject("Max trades reached")

    if stats["losses"] >= 2:
        return reject("2 losses hit – soft stop")

    if stats["r_net"] <= -CONFIG["hard_stop_after_r_loss"]:
        return reject("Daily drawdown limit reached")

    # --- QUALITY SCORING ---
    score = CONFIG["quality_threshold"]["base"]

    if "sweep" in notes:
        score += 10
    if "reclaim" in notes:
        score += 10
    if "strong" in notes:
        score += 5
    if setup:
        score += 10

    min_score = CONFIG["quality_threshold"]["base"]
    if stats["losses"] > 0:
        min_score = CONFIG["quality_threshold"]["after_loss"]

    if score < min_score:
        return reject("Quality score too low", score)

    plan = {
        "entry": signal.get("price"),
        "stop": "Structure or ATR (wider)",
        "tp": "1.3R – 2R",
        "trail": "After +0.8R → ATR trail"
    }

    return approve(plan, score)

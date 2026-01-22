from flask import Flask, request, jsonify
from rules import evaluate_signal
from journal import log_signal

app = Flask(__name__)

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(force=True, silent=True)
    decision = evaluate_signal(data)
    log_signal(data, decision)
    return jsonify(decision)

@app.route("/")
def home():
    return "AI Prop Coach is running"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

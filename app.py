from flask import Flask, render_template, request, jsonify
import numpy as np
import pickle
import os
import random
from datetime import datetime, timedelta

app = Flask(__name__)

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH  = os.path.join(BASE_DIR, "models", "mindsignal_model.pkl")
SCALER_PATH = os.path.join(BASE_DIR, "models", "mindsignal_scaler.pkl")

model, scaler = None, None
DEMO_MODE = True

try:
    if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
        with open(MODEL_PATH, "rb") as f:
            model = pickle.load(f)
        with open(SCALER_PATH, "rb") as f:
            scaler = pickle.load(f)
        DEMO_MODE = False
        print("✓ Model loaded — live prediction mode")
    else:
        print("⚠ Model not found — demo mode active")
except Exception as e:
    print(f"Model load error: {e}")


def predict_risk(sleep, conversations, unlocks, stationary, screen_time):
    if DEMO_MODE:
        score = 0
        score += max(0, (7 - sleep) * 12)
        score += max(0, (5 - conversations) * 5)
        score += max(0, (unlocks - 80) * 0.25)
        score += stationary * 25
        score += max(0, (screen_time - 200) * 0.08)
        return round(min(100, max(0, float(score))), 1)
    else:
        try:
            sleep_7d_avg    = 7.0
            sleep_deviation = sleep - 7.0
            walking_pct     = 1 - stationary
            activity_7d_avg = 0.5
            conv_7d_avg     = 5.0
            social_drop     = conversations - 5.0
            total_screen    = screen_time * 60
            phone_7d_avg    = 150 * 60

            features = np.array([[
                sleep,
                sleep_7d_avg,
                sleep_deviation,
                stationary,
                walking_pct,
                activity_7d_avg,
                conversations,
                conv_7d_avg,
                social_drop,
                unlocks,
                total_screen,
                phone_7d_avg
            ]])

            scaled = scaler.transform(features)
            score  = model.predict_proba(scaled)[0][1] * 100
            return round(float(score), 1)

        except Exception as e:
            print(f"Prediction error: {e}")
            return 0.0


def get_tier(score):
    if score < 40:   return "low"
    elif score < 70: return "medium"
    else:            return "high"


def get_status_message(tier, score):
    messages = {
        "low":    f"You're in a stable zone ({score}/100). Your sleep, activity, and social patterns look healthy. Keep it up.",
        "medium": f"Some signals are elevated ({score}/100). Your patterns show mild stress. Small adjustments today can prevent escalation.",
        "high":   f"Multiple stress signals detected ({score}/100). Sleep deficit and social withdrawal are compounding. Take action now."
    }
    return messages[tier]


def get_nudges(score, sleep, conversations, unlocks):
    nudges = []

    if sleep < 5.5:
        nudges.append({
            "icon": "🌙",
            "title": "Critical sleep deficit",
            "body": f"You slept {sleep:.1f} hrs. Tonight: phone off at 10pm.",
            "priority": "high"
        })
    elif sleep < 7:
        nudges.append({
            "icon": "😴",
            "title": "Mild sleep deficit",
            "body": f"You slept {sleep:.1f} hrs. Try sleeping 30 mins earlier this week.",
            "priority": "medium"
        })

    if conversations == 0:
        nudges.append({
            "icon": "🔇",
            "title": "Zero social contact today",
            "body": "Text one person right now — even a meme counts.",
            "priority": "high"
        })
    elif conversations < 3:
        nudges.append({
            "icon": "💬",
            "title": "Below social baseline",
            "body": "Fewer conversations than usual. Reach out to one person today.",
            "priority": "medium"
        })

    if unlocks > 120:
        nudges.append({
            "icon": "📱",
            "title": "High phone usage",
            "body": f"{int(unlocks)} unlocks detected. Try 20-min phone-free blocks.",
            "priority": "medium"
        })

    if score > 70:
        nudges.append({
            "icon": "🆘",
            "title": "High stress pattern",
            "body": "Take a 10-minute walk outside right now.",
            "priority": "high"
        })

    nudges.append({
        "icon": "💧",
        "title": "Micro-habit of the day",
        "body": "Drink a glass of water before your next task.",
        "priority": "low"
    })

    if score < 40:
        nudges.append({
            "icon": "⭐",
            "title": "You're in a good zone",
            "body": "Your current habits are working. Keep them consistent.",
            "priority": "low"
        })

    return nudges[:4]


def generate_trend(current_score):
    trend = []
    score = max(15, current_score - random.randint(5, 25))
    for i in range(30):
        score += random.uniform(-6, 6)
        score  = max(5, min(95, score))
        if i == 29:
            score = current_score
        date_str = (datetime.now() - timedelta(days=29 - i)).strftime("%b %d")
        trend.append({"date": date_str, "score": round(score, 1)})
    return trend


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", demo_mode=DEMO_MODE)


@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data received"}), 400

        sleep       = float(data.get("sleep", 7))
        conv        = float(data.get("conversations", 5))
        unlocks     = float(data.get("unlocks", 50))
        stationary  = float(data.get("stationary", 0.5))
        screen_time = float(data.get("screen_time", 150))

        score = predict_risk(sleep, conv, unlocks, stationary, screen_time)
        tier  = get_tier(score)

        return jsonify({
            "score":   float(score),
            "tier":    tier,
            "label":   tier.capitalize() + " Risk",
            "message": get_status_message(tier, score),
            "nudges":  get_nudges(score, sleep, conv, unlocks),
            "trend":   generate_trend(score),
            "sos":     bool(score >= 75),
            "demo":    bool(DEMO_MODE)
        })

    except Exception as e:
        print(f"Route error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)
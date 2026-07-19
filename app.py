# ================================================================
#  FLASK LESSON 1: What is Flask?
#  Flask is a lightweight web framework for Python.
#  It lets you build websites and APIs using Python functions.
#  When someone opens your website in a browser, Flask decides
#  which Python function runs and what HTML to send back.
# ================================================================

# LESSON 2: Importing Flask
# 'Flask' is the main class — it creates your web application
# 'render_template' tells Flask to find an HTML file and send it
# 'request' lets you read data sent FROM the browser (form inputs, JSON)
# 'jsonify' converts a Python dict into JSON — used for API responses
from flask import Flask, render_template, request, jsonify

import numpy as np       # math operations
import pickle            # load your saved ML model
import os                # check if files exist
import random            # for generating demo trend data
from datetime import datetime, timedelta  # for date calculations

# ================================================================
#  LESSON 3: Creating the Flask app
#  Flask(__name__) creates your app.
#  __name__ is a special Python variable — it holds the name of
#  the current file. Flask uses it to find your templates/ and
#  static/ folders relative to this file.
# ================================================================
app = Flask(__name__)

# ================================================================
#  LESSON 4: Loading your ML model
#  pickle.load() reads the .pkl file you saved after training.
#  We wrap it in try/except so if the model file doesn't exist
#  yet, the app still runs in demo mode instead of crashing.
# ================================================================
model, scaler = None, None
DEMO_MODE = True

import os
import pickle

# Get the directory where app.py is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Path to model files
MODEL_PATH = os.path.join(BASE_DIR, "models", "mindsignal_model.pkl")
SCALER_PATH = os.path.join(BASE_DIR, "models", "mindsignal_scaler.pkl")

# Default to demo mode
DEMO_MODE = True

# Get the directory where app.py is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Path to model files
MODEL_PATH = os.path.join(BASE_DIR, "models", "mindsignal_model.pkl")
SCALER_PATH = os.path.join(BASE_DIR, "models", "mindsignal_scaler.pkl")

# Default to demo mode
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
        print("⚠ Model or scaler not found — demo mode active")
        print(f"Model path : {MODEL_PATH}")
        print(f"Scaler path: {SCALER_PATH}")

except Exception as e:
    print(f"❌ Model load error: {e}")
    print("⚠ Falling back to demo mode")
# ================================================================
#  LESSON 5: Helper functions (pure Python, not Flask-specific)
#  These run the actual ML logic. Keep business logic separate
#  from Flask routes — cleaner and easier to debug.
# ================================================================

def predict_risk(sleep, conversations, unlocks, stationary, screen_time):
    if DEMO_MODE:
        score = 0
        score += max(0, (7 - sleep) * 12)
        score += max(0, (5 - conversations) * 5)
        score += max(0, (unlocks - 80) * 0.25)
        score += stationary * 25
        score += max(0, (screen_time - 200) * 0.08)
        return round(min(100, max(0, score)), 1)
    else:
        try:
            sleep_7d_avg    = 7.0                    # assumed baseline
            sleep_deviation = sleep - 7.0            # deviation from baseline
            walking_pct     = 1 - stationary         # inverse of stationary
            activity_7d_avg = 0.5                    # assumed baseline
            conv_7d_avg     = 5.0                    # assumed baseline
            social_drop     = conversations - 5.0    # deviation from baseline
            total_screen    = screen_time * 60       # convert mins to seconds
            phone_7d_avg    = 150 * 60               # assumed baseline in seconds

            features = np.array([[
                sleep,            # sleep_hrs
                sleep_7d_avg,     # sleep_7d_avg
                sleep_deviation,  # sleep_deviation
                stationary,       # stationary_pct
                walking_pct,      # walking_pct
                activity_7d_avg,  # activity_7d_avg
                conversations,    # n_conversations
                conv_7d_avg,      # conv_7d_avg
                social_drop,      # social_drop
                unlocks,          # n_unlocks
                total_screen,     # total_screen_secs
                phone_7d_avg      # phone_7d_avg
            ]])

            print(f"Feature shape: {features.shape}")
            scaled = scaler.transform(features)
            return round(model.predict_proba(scaled)[0][1] * 100, 1)

        except Exception as e:
            print(f"Prediction error: {e}")
            return 0.0


def get_tier(score):
    """Convert score to tier string."""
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
    """Return personalised nudge cards based on inputs."""
    nudges = []

    if sleep < 5.5:
        nudges.append({
            "icon": "🌙",
            "title": "Critical sleep deficit",
            "body": f"You slept {sleep:.1f} hrs — that's {7 - sleep:.1f} hrs below the recommended 7. Tonight: phone off at 10pm.",
            "priority": "high"
        })
    elif sleep < 7:
        nudges.append({
            "icon": "😴",
            "title": "Mild sleep deficit",
            "body": f"You slept {sleep:.1f} hrs. Try sleeping 30 mins earlier this week — cumulative effect is significant.",
            "priority": "medium"
        })

    if conversations == 0:
        nudges.append({
            "icon": "🔇",
            "title": "Zero social contact today",
            "body": "Social withdrawal is the strongest early signal of burnout. Text one person right now — even a meme counts.",
            "priority": "high"
        })
    elif conversations < 3:
        nudges.append({
            "icon": "💬",
            "title": "Below social baseline",
            "body": "Fewer conversations than your usual. Isolation compounds stress. Reach out to one person today.",
            "priority": "medium"
        })

    if unlocks > 120:
        nudges.append({
            "icon": "📱",
            "title": "High phone usage",
            "body": f"{unlocks} unlocks suggests anxious phone-checking. Try 20-min phone-free blocks while studying.",
            "priority": "medium"
        })

    if score > 70:
        nudges.append({
            "icon": "🆘",
            "title": "High stress pattern",
            "body": "Multiple signals are elevated simultaneously. Take a 10-minute walk outside right now — not later.",
            "priority": "high"
        })

    # Always add one low-effort positive nudge
    nudges.append({
        "icon": "💧",
        "title": "Micro-habit of the day",
        "body": "Drink a glass of water before your next task. Small physical resets reduce cognitive load measurably.",
        "priority": "low"
    })

    if score < 40:
        nudges.append({
            "icon": "⭐",
            "title": "You're in a good zone",
            "body": "Your sleep and social patterns are healthy. These exact habits are what protect you during exam stress.",
            "priority": "low"
        })

    return nudges[:4]  # Max 4 nudges — more feels overwhelming


def generate_trend(current_score):
    """Generate a realistic-looking 30-day trend ending at current score."""
    trend = []
    # Start from a random historical baseline
    score = max(15, current_score - random.randint(5, 25))

    for i in range(30):
        # Add realistic noise
        score += random.uniform(-6, 6)
        score = max(5, min(95, score))

        # Last day = actual current score
        if i == 29:
            score = current_score

        date_str = (datetime.now() - timedelta(days=29 - i)).strftime("%b %d")
        trend.append({"date": date_str, "score": round(score, 1)})

    return trend


# ================================================================
#  LESSON 6: Routes — the heart of Flask
#
#  A "route" is a URL path mapped to a Python function.
#  @app.route("/") means: when someone visits your-site.com/
#  run the function below it.
#
#  Flask calls these functions "view functions".
#  Whatever a view function returns is sent to the browser.
# ================================================================

# LESSON 7: The home route
# @app.route("/") — the decorator that registers this URL
# methods=["GET"] — GET means browser is just loading a page
# render_template("index.html") — finds templates/index.html
# and sends it to the browser as HTML
@app.route("/", methods=["GET"])
def index():
    # We pass demo_mode into the template so the HTML can
    # show a "Demo Mode" badge if the real model isn't loaded
    return render_template("index.html", demo_mode=DEMO_MODE)


# ================================================================
#  LESSON 8: API routes
#
#  This route is called by JavaScript (not by the browser URL bar).
#  methods=["POST"] — POST means data is being SENT to the server.
#  The browser JS sends the slider values as JSON.
#  Flask reads them, runs the model, sends back a JSON response.
#
#  This pattern is called AJAX — the page doesn't reload,
#  it just updates specific parts dynamically.
# ================================================================
@app.route("/predict", methods=["POST"])
def predict():
    # LESSON 9: Reading JSON sent from the browser
    # request.get_json() reads the body of the POST request
    # and converts it from JSON string to Python dict
    data = request.get_json()

    # Extract each value with a sensible default using .get()
    # The second argument to .get() is the default if key missing
    sleep       = float(data.get("sleep", 7))
    conv        = float(data.get("conversations", 5))
    unlocks     = float(data.get("unlocks", 50))
    stationary  = float(data.get("stationary", 0.5))
    screen_time = float(data.get("screen_time", 150))

    # Run prediction
    score = predict_risk(sleep, conv, unlocks, stationary, screen_time)
    tier  = get_tier(score)

    # LESSON 10: jsonify()
    # Converts a Python dict to a proper JSON HTTP response.
    # The browser's JavaScript receives this and reads it.
    return jsonify({
        "score":   score,
        "tier":    tier,
        "label":   tier.capitalize() + " Risk",
        "message": get_status_message(tier, score),
        "nudges":  get_nudges(score, sleep, conv, unlocks),
        "trend":   generate_trend(score),
        "sos":     score >= 75,
        "demo":    DEMO_MODE
    })


# ================================================================
#  LESSON 11: Running the app
#
#  if __name__ == "__main__": only runs this block when you
#  execute this file directly (python app.py).
#  It does NOT run when Flask imports it internally.
#
#  debug=True — auto-reloads when you save changes. Essential
#  during development. NEVER use in production.
#  port=5000 — the URL will be http://127.0.0.1:5000
# ================================================================
if __name__ == "__main__":
    app.run(debug=True, port=5000)

import csv


@app.route("/checkin", methods=["POST"])
def checkin():
    data = request.get_json()
    data['timestamp'] = datetime.now().isoformat()
    
    with open('data/checkins.csv', 'a', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data.keys())
        writer.writerow(data)
    
    return jsonify({"status": "saved"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)
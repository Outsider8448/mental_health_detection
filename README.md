# 🧠 MindSignal

**AI-powered early stress and burnout detection for college students**

Built for Samsung Solve for Tomorrow 2026 — Environmental Sustainability & Health theme.

---

## The Problem

India has 200M+ people with untreated mental health conditions. College students
are the highest-risk demographic. Existing apps require users to actively seek
help — a barrier the most at-risk students never cross.

MindSignal works silently in the background, detecting stress signals before
the student consciously recognises them.

---

## How It Works

MindSignal analyses 5 passive behavioural signals:

| Signal | What it measures |
|---|---|
| Sleep hours | Screen-off duration proxy |
| Conversations | Social interaction frequency |
| Phone unlocks | Anxious phone-checking behaviour |
| Sedentary time | Physical activity level |
| Screen time | Total daily phone usage |

These signals feed into a **Random Forest classifier** trained on the
StudentLife dataset (Dartmouth University) — 48 college students tracked
over 10 weeks with validated stress labels.

---

## Tech Stack

- **ML Model:** Random Forest (scikit-learn) trained on StudentLife dataset
- **Backend:** Flask (Python)
- **Frontend:** HTML, CSS, JavaScript
- **Deployment:** Render.com

---

## Features

- Real-time risk score (0–100) with animated gauge
- 30-day trend chart
- Personalised nudge recommendations
- SOS alert to trusted contact when score exceeds 75
- Crisis and healthy scenario simulation

---

## Live Demo

[mindsignal-v1.onrender.com](https://mindsignal-v1.onrender.com)

---

## Run Locally

```bash
git clone https://github.com/yourusername/mindsignal.git
cd mindsignal
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`

---

## Dataset

**StudentLife** — Dartmouth College  
48 students · 10 weeks · Android phones  
[studentlife.cs.dartmouth.edu](https://studentlife.cs.dartmouth.edu)

---

## Project Structure

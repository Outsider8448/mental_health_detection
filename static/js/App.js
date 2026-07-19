// ================================================================
//  MindSignal — app.js
//  JS LESSON 1: What does this file do?
//  This file runs IN THE BROWSER — not on the server.
//  It handles: slider updates, sending data to Flask,
//  reading the response, and updating the page dynamically.
//  Flask sends the HTML once. After that, JS updates the page
//  WITHOUT reloading — this is called AJAX.
// ================================================================

// JS LESSON 2: let vs const
// const = value never changes (use by default)
// let   = value will change later
let trendChart = null;  // will hold the Chart.js instance

// JS LESSON 3: The color map
// Object mapping tier string to a colour value
// Used in multiple places — define once, reference everywhere
const TIER_COLORS = {
  low:    "#4ade80",   // green
  medium: "#fbbf24",   // yellow
  high:   "#f87171"    // red
};

// ── SLIDER CHANGE HANDLER ──────────────────────────────────────

// JS LESSON 4: Functions
// Called from HTML: oninput="sliderChange('sleep', this.value, 'h')"
// 'this.value' in HTML = the slider's current value
// id    = which signal (sleep, conv, etc.)
// val   = the number value
// suffix = unit string to append (h, %, m, or empty)
function sliderChange(id, val, suffix) {
  // Update the display label
  // document.getElementById finds an element by its id attribute
  document.getElementById("lbl-" + id).textContent = val + suffix;

  // Update the signal card's warning state based on the value
  updateSignalState(id, parseFloat(val));
}

// ── SIGNAL STATE (colour feedback) ────────────────────────────

function updateSignalState(id, val) {
  // Map: signal id → thresholds and messages
  const rules = {
    sleep:      { warn: 6,   danger: 4.5,  warnMsg: "Below recommended",  dangerMsg: "Critical deficit" },
    conv:       { warn: 3,   danger: 0,    warnMsg: "Below baseline",     dangerMsg: "Social isolation" },
    unlocks:    { warn: 100, danger: 150,  warnMsg: "Above average",      dangerMsg: "Anxious checking" },
    stationary: { warn: 70,  danger: 85,   warnMsg: "Mostly sedentary",   dangerMsg: "Very sedentary" },
    screen:     { warn: 300, danger: 450,  warnMsg: "High screen time",   dangerMsg: "Excessive usage" },
  };

  const rule = rules[id];
  if (!rule) return;

  // JS LESSON 5: classList
  // classList.remove/add lets you toggle CSS classes on elements
  const card   = document.getElementById("sig-" + id);
  const status = document.getElementById("st-" + id);

  // Reset
  card.classList.remove("warn", "danger");
  status.classList.remove("warn", "danger");

  // For unlocks/stationary/screen: higher = worse
  // For sleep/conv: lower = worse
  const highIsBad = ["unlocks", "stationary", "screen"].includes(id);

  if (highIsBad) {
    if (val >= rule.danger) {
      card.classList.add("danger");
      status.classList.add("danger");
      status.textContent = rule.dangerMsg;
    } else if (val >= rule.warn) {
      card.classList.add("warn");
      status.classList.add("warn");
      status.textContent = rule.warnMsg;
    } else {
      status.textContent = "Normal range";
    }
  } else {
    if (val <= rule.danger) {
      card.classList.add("danger");
      status.classList.add("danger");
      status.textContent = rule.dangerMsg;
    } else if (val <= rule.warn) {
      card.classList.add("warn");
      status.classList.add("warn");
      status.textContent = rule.warnMsg;
    } else {
      status.textContent = "Normal range";
    }
  }
}

// ── SCENARIO SIMULATORS ────────────────────────────────────────

function simulateCrisis() {
  // JS LESSON 6: Changing element properties
  // element.value sets the slider's position
  setSlider("sl-sleep",      "3.5",  "lbl-sleep",      "3.5", "h",  "sleep",      3.5);
  setSlider("sl-conv",       "0",    "lbl-conv",       "0",   "",   "conv",       0);
  setSlider("sl-unlocks",    "175",  "lbl-unlocks",    "175", "",   "unlocks",    175);
  setSlider("sl-stationary", "90",   "lbl-stationary", "90",  "%",  "stationary", 90);
  setSlider("sl-screen",     "520",  "lbl-screen",     "520", "m",  "screen",     520);
  setTimeout(analyze, 400);   // analyze after 400ms so sliders animate first
}

function simulateHealthy() {
  setSlider("sl-sleep",      "8",   "lbl-sleep",      "8",  "h",  "sleep",      8);
  setSlider("sl-conv",       "12",  "lbl-conv",       "12", "",   "conv",       12);
  setSlider("sl-unlocks",    "30",  "lbl-unlocks",    "30", "",   "unlocks",    30);
  setSlider("sl-stationary", "30",  "lbl-stationary", "30", "%",  "stationary", 30);
  setSlider("sl-screen",     "90",  "lbl-screen",     "90", "m",  "screen",     90);
  setTimeout(analyze, 400);
}

function setSlider(sliderId, sliderVal, lblId, lblVal, suffix, signalId, numVal) {
  document.getElementById(sliderId).value = sliderVal;
  document.getElementById(lblId).textContent = lblVal + suffix;
  updateSignalState(signalId, numVal);
}

// ── MAIN ANALYZE FUNCTION ──────────────────────────────────────

// JS LESSON 7: async/await
// async makes the function asynchronous — it can pause and wait.
// await pauses until the fetch (network request) finishes.
// Without this, the code would continue before Flask responds.
async function analyze() {
  // Read all slider values
  const inputs = {
    sleep:         parseFloat(document.getElementById("sl-sleep").value),
    conversations: parseInt(document.getElementById("sl-conv").value),
    unlocks:       parseInt(document.getElementById("sl-unlocks").value),
    stationary:    parseFloat(document.getElementById("sl-stationary").value) / 100,
    screen_time:   parseInt(document.getElementById("sl-screen").value)
  };

  // Loading state on button
  const btn = document.querySelector(".btn-analyze");
  const txt = document.querySelector(".btn-text");
  const spn = document.getElementById("spinner");
  txt.textContent = "Analyzing...";
  spn.classList.remove("hidden");
  btn.disabled = true;

  try {
    // JS LESSON 8: fetch API
    // fetch() sends an HTTP request to your Flask server.
    // Method POST = sending data. GET = just loading a page.
    // headers tells Flask the body is JSON.
    // body = the actual data — JSON.stringify converts JS object → JSON string.
    const response = await fetch("/predict", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify(inputs)
    });

    // JS LESSON 9: Reading the response
    // response.json() reads the JSON Flask sent back
    // and converts it to a JavaScript object.
    const data = await response.json();

    // Update everything on the page
    updateUI(data);

  } catch (error) {
    // JS LESSON 10: Error handling
    // catch() runs if fetch fails (server not running, network error)
    console.error("Fetch error:", error);
    document.getElementById("status-msg").textContent =
      "⚠ Could not connect to Flask server. Run: python app.py";
  } finally {
    // finally runs whether success or error
    txt.textContent = "Analyze Now";
    spn.classList.add("hidden");
    btn.disabled = false;
  }
}

// ── UI UPDATE FUNCTIONS ────────────────────────────────────────

function updateUI(data) {
  const { score, tier, message, nudges, trend, sos } = data;

  // Update hero score
  document.getElementById("hero-score").textContent = Math.round(score);

  // Gauge
  animateGauge(score, tier);

  // Status message
  const msgEl = document.getElementById("status-msg");
  msgEl.textContent = message;
  msgEl.className = "status-message " + tier;

  // Tier badge
  const badge = document.getElementById("gauge-tier-badge");
  badge.textContent = tier.charAt(0).toUpperCase() + tier.slice(1) + " Risk";
  badge.className   = "tier-badge tier-" + tier;

  // Legend
  ["low", "medium", "high"].forEach(t => {
    document.getElementById("leg-" + t)
      .classList.toggle("active", t === tier);
  });

  // SOS
  document.getElementById("sos-alert")
    .classList.toggle("hidden", !sos);

  // Chart badge
  const direction = trend[29].score > trend[0].score ? "↑ Rising" : "↓ Falling";
  document.getElementById("chart-badge").textContent = direction;

  // Render chart and nudges
  renderChart(trend, tier);
  renderNudges(nudges);
}

// ── GAUGE ANIMATION ────────────────────────────────────────────

function animateGauge(score, tier) {
  const arc = document.getElementById("gauge-arc");
  const num = document.getElementById("gauge-number");

  // Arc math:
  // The SVG path is a semicircle with total length 283px.
  // stroke-dashoffset controls how much of the arc is hidden.
  // offset=283 → fully hidden. offset=0 → fully shown.
  // To show X% of the arc: offset = 283 - (score/100 * 283)
  const total  = 283;
  const offset = total - (score / 100) * total;

  arc.style.strokeDashoffset = offset;
  arc.style.stroke           = TIER_COLORS[tier];

  // Animate the number counting up
  let current = parseInt(num.textContent) || 0;
  const target = Math.round(score);
  const steps  = 40;
  const delta  = (target - current) / steps;
  let frame    = 0;

  // JS LESSON 11: setInterval
  // Runs a function repeatedly every N milliseconds.
  // clearInterval stops it.
  const timer = setInterval(() => {
    frame++;
    current += delta;
    if (frame >= steps) {
      current = target;
      clearInterval(timer);
    }
    num.textContent = Math.round(current);
  }, 20);  // 20ms * 40 steps = 800ms total animation
}

// ── NUDGE CARDS ────────────────────────────────────────────────

function renderNudges(nudges) {
  const grid = document.getElementById("nudge-grid");
  grid.innerHTML = "";  // clear previous nudges

  nudges.forEach((n, index) => {
    // JS LESSON 12: Creating elements dynamically
    // createElement creates a new HTML element in memory.
    // We set its properties, then append to the page.
    const card = document.createElement("div");
    card.className = `nudge-item ${n.priority}`;
    // CSS animationDelay staggers each card's entrance
    card.style.animationDelay = `${index * 0.08}s`;

    // innerHTML sets the HTML content inside the element
    card.innerHTML = `
      <div class="nudge-emoji">${n.icon}</div>
      <div class="nudge-title">${n.title}</div>
      <div class="nudge-body">${n.body}</div>
    `;

    grid.appendChild(card);  // add to the page
  });
}

// ── TREND CHART ────────────────────────────────────────────────

function renderChart(trend, tier) {
  const color = TIER_COLORS[tier];
  const ctx   = document.getElementById("trend-chart").getContext("2d");

  // Destroy old chart before creating new one
  // (Chart.js requires this to avoid canvas conflicts)
  if (trendChart) {
    trendChart.destroy();
  }

  trendChart = new Chart(ctx, {
    type: "line",
    data: {
      labels:   trend.map(d => d.date),    // x-axis: dates
      datasets: [{
        label:           "Risk Score",
        data:            trend.map(d => d.score),  // y-axis: scores
        borderColor:     color,
        backgroundColor: color + "15",      // hex + alpha (very transparent)
        borderWidth:     2,
        pointRadius:     0,                // no dots on the line
        pointHoverRadius: 4,               // dots appear on hover
        fill:            true,             // fill area under the line
        tension:         0.4              // curve smoothness 0=sharp 1=very curved
      }]
    },
    options: {
      responsive:         true,
      maintainAspectRatio: false,
      animation: {
        duration: 800,
        easing:   "easeInOutQuart"
      },
      plugins: {
        legend: { display: false },     // hide the legend
        tooltip: {
          backgroundColor: "#111d30",
          borderColor:     "#1a2235",
          borderWidth:     1,
          titleColor:      "#94a3b8",
          bodyColor:       "#f1f5f9",
          callbacks: {
            label: ctx => ` Risk: ${ctx.parsed.y.toFixed(1)}`
          }
        }
      },
      scales: {
        x: {
          grid:  { color: "rgba(255,255,255,0.04)" },
          ticks: { color: "#2d3f55", maxTicksLimit: 7, font: { size: 10 } }
        },
        y: {
          min:   0,
          max:   100,
          grid:  { color: "rgba(255,255,255,0.04)" },
          ticks: { color: "#2d3f55", font: { size: 10 } }
        }
      }
    }
  });
}

// ── INIT ───────────────────────────────────────────────────────

// JS LESSON 13: DOMContentLoaded
// Fires when the HTML is fully loaded and parsed.
// Always wrap init code here — don't run before HTML exists.
document.addEventListener("DOMContentLoaded", () => {
  // Run initial analysis with default slider values
  setTimeout(analyze, 500);
});
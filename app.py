# farm_dashboard_flask_app.py
# Single-file Flask app that serves a dashboard for farm monitoring (KPIs, AI panels, charts, heatmap)
# - Uses Bootstrap 5 (CDN) for layout and components
# - Uses Chart.js (CDN) for charts
# - Serves sample JSON endpoints that the front-end fetches. Replace with real data sources as needed.

from flask import Flask, jsonify, render_template_string
from datetime import datetime, timedelta
import random

app = Flask(__name__)

# ---------------------------
# Sample data generation helpers
# ---------------------------

def sample_kpis():
    return {
        "total_live_animals": 1248,
        "total_feed_cost_today": 985.50,
        "total_mortality_this_month": 7,
        "total_inventory": 4320,
        "health_risk_percentage": 12.3,
        "profit_loss_per_lot": [
            {"lot": "A1", "profit_loss": 1200},
            {"lot": "B2", "profit_loss": -300},
            {"lot": "C3", "profit_loss": 560}
        ],
        "expected_selling_date": (datetime.now() + timedelta(days=45)).strftime('%Y-%m-%d'),
        "biological_asset_value": 452300.75
    }


def sample_ai_insights():
    # Barns with random health risk values (0-100)
    barns = {f"Barn {i}": random.randint(2, 90) for i in range(1, 13)}

    # weight gain actual vs predicted (last 14 days)
    dates = [(datetime.now() - timedelta(days=i)).strftime('%b %d') for i in reversed(range(14))]
    weight_actual = [round(20 + random.uniform(-1.5, 2.5) + i*0.3, 2) for i in range(14)]
    weight_predicted = [round(x + random.uniform(-0.5, 0.7), 2) for x in weight_actual]

    # feed usage vs ideal
    feed_usage = [round(100 + random.uniform(-20, 40)) for _ in range(7)]
    ideal_feed = [100 for _ in range(7)]
    days7 = [(datetime.now() - timedelta(days=i)).strftime('%a') for i in reversed(range(7))]

    # forecasted profit next 90 days (simple projection)
    forecast = []
    base = 500
    for i in range(90):
        base += random.uniform(-50, 80)
        forecast.append({"date": (datetime.now() + timedelta(days=i)).strftime('%Y-%m-%d'), "profit": round(base, 2)})

    # trip delays predicted
    trips = [
        {"trip_id": f"T{100+i}", "predicted_delay_minutes": random.choice([0, 5, 10, 15, 30]), "risk": random.choice(['low','medium','high'])}
        for i in range(6)
    ]

    return {
        "barn_health": barns,
        "weight": {"labels": dates, "actual": weight_actual, "predicted": weight_predicted},
        "feed": {"labels": days7, "actual": feed_usage, "ideal": ideal_feed},
        "profit_forecast": forecast,
        "trip_delays": trips
    }

# ---------------------------
# API endpoints
# ---------------------------

@app.route('/api/kpis')
def api_kpis():
    return jsonify(sample_kpis())

@app.route('/api/ai_insights')
def api_ai_insights():
    return jsonify(sample_ai_insights())

@app.route('/api/heatmap')
def api_heatmap():
    # returns barn risk mapping (same as ai_insights barn_health for demo)
    return jsonify(sample_ai_insights()["barn_health"])

# ---------------------------
# Front-end (single template)
# ---------------------------

TEMPLATE = r'''
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>AgriFat AI Dashboard</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.3.0/dist/chart.umd.min.js"></script>
<style>

:root{
    --c-teal:#74e6c4;
    --c-blue:#7daeff;
    --c-yellow:#ffd857;
    --c-orange:#ff8d61;
    --c-red:#ff5d66;
}

/* Background */
body{
    margin:0;
    font-family:Inter, Arial, sans-serif;
    background:#f7f8fc; /* light grey / off-white */
    color:#06233b;
}

.header{
    background: linear-gradient(90deg,
        #e86bcf,  
        #a05ee8,  
        #c06cf2   
    );
    color:#053057;
    padding:4px 10px;
    box-shadow:0 6px 20px rgba(0,0,0,0.1);
}

.panel{
    background:linear-gradient(180deg,#ffffffd8,#f7e8ff);
    border-radius:12px;
    padding:16px;
    backdrop-filter:blur(10px);
    box-shadow:0 8px 20px rgba(0,0,0,0.08);
    border:1px solid rgba(255,255,255,0.6);
}

/* ------------------------------ */
/* ⭐ DISNEY MAGIC HEATMAP ⭐ */
/* ------------------------------ */

.heatbox{
    display:grid;
    grid-template-columns:repeat(4,1fr);
    gap:12px;
}

.barn{
    padding:12px;
    border-radius:8px;
    color:#fff;
    text-align:center;
    font-weight:700;
}

/* Lighter versions of your original heatmap colors */

.risk-0{
    background:linear-gradient(135deg,#68eadd,#74e6c4); /* lighter teal/green */
}

.risk-20{
    background:linear-gradient(135deg,#9ac7ff,#7daeff); /* softer blue */
}

.risk-40{
    background:linear-gradient(135deg,#ffe58c,#ffd857); /* gentle yellow */
    color:#333;
}

.risk-60{
    background:linear-gradient(135deg,#ffb38a,#ff8d61); /* softer orange */
}

.risk-80{
    background:linear-gradient(135deg,#ff7a98,#ff5d66); /* lighter red-pink */
}


/* KPI cards */
.kpi-row{
    display:grid;
    grid-template-columns:repeat(auto-fit,minmax(220px,1fr));
    gap:18px;
}
.kpi-card{perspective:1000px;}
.kpi-card-inner{
    position:relative;
    transition:transform .65s;
    transform-style:preserve-3d;
    height:140px;
}
.kpi-card:hover .kpi-card-inner{transform:rotateY(180deg);}

.kpi-front,.kpi-back{
    position:absolute;
    inset:0;
    border-radius:12px;
    padding:16px;
    display:flex;
    flex-direction:column;
    justify-content:center;
    background:linear-gradient(180deg,#ffffff,#f9e7ff);
    border:1px solid rgba(255,255,255,0.7);
    box-shadow:0 6px 18px rgba(0,0,0,0.08);
    backface-visibility:hidden;
}
.kpi-back{transform:rotateY(180deg);}

.kpi-title{font-size:0.9rem;color:#a376d9;}
.kpi-value{font-size:2rem;font-weight:700;color:#4b2a69;}
.kpi-meta{margin-top:6px;color:#875fa8;}

.charts-grid{
    display:grid;
    grid-template-columns:1fr 1fr;
    gap:18px;
    margin-top:14px;
}

@media (max-width:900px){
    .charts-grid{grid-template-columns:1fr;}
    .heatbox{grid-template-columns:repeat(2,1fr);}
}

#donutMort {
    width: 200px !important;
    height: 200px !important;
  }
  #trendInv {
    width: 300px !important;
    height: 150px !important;
  }
  
</style>


  </head>
  <body>
    <header class="header d-flex align-items-center justify-content-between">
      <div>
        <h3 class="mb-0">AgriFat AI Dashboard</h3>
        <div class="small-muted">Real-time KPIs & AI Insights</div>
      </div>
      <div>
        <div class="text-end small">Generated: {{ now }}</div>
      </div>
    </header>

    <main class="container my-4">

      <!-- KPI Row (flip cards) -->
      <section class="kpi-row">
        <!-- Total Live Animals -->
        <div class="kpi-card">
          <div class="kpi-card-inner">
            <div class="kpi-front panel">
              <div class="kpi-title">Total Live Animals</div>
              <div id="k_live" class="kpi-value">—</div>
              <div class="kpi-meta">Current count across all lots</div>
            </div>
            <div class="kpi-back panel">
              <div class="kpi-title">Live Animals (details)</div>
              <div id="k_live_back" class="kpi-value">—</div>
              <div class="kpi-meta">Updated hourly · Source: inventory_service</div>
            </div>
          </div>
        </div>

        <!-- Feed Cost Today -->
        <div class="kpi-card">
          <div class="kpi-card-inner">
            <div class="kpi-front panel">
              <div class="kpi-title">Total Feed Cost Today</div>
              <div id="k_feed" class="kpi-value">—</div>
              <div class="kpi-meta">Daily expenditure (local currency)</div>
            </div>
            <div class="kpi-back panel">
              <div class="kpi-title">Feed details</div>
              <div id="k_feed_back" class="kpi-value">—</div>
              <div class="kpi-meta">Projected weekly cost included</div>
            </div>
          </div>
        </div>

        <!-- Mortality This Month -->
        <div class="kpi-card">
          <div class="kpi-card-inner">
            <div class="kpi-front panel">
              <div class="kpi-title">Total Mortality This Month</div>
              <div id="k_mort" class="kpi-value">—</div>
              <div class="kpi-meta">Month-to-date</div>
            </div>
            <div class="kpi-back panel">
              <div class="kpi-title">Mortality trend</div>
              <div id="k_mort_back" class="kpi-value">—</div>
              <div class="kpi-meta">Compare to last month</div>
            </div>
          </div>
        </div>

        <!-- Total Inventory -->
        <div class="kpi-card">
          <div class="kpi-card-inner">
            <div class="kpi-front panel">
              <div class="kpi-title">Total Inventory</div>
              <div id="k_inv" class="kpi-value">—</div>
              <div class="kpi-meta">Feed & supplies</div>
            </div>
            <div class="kpi-back panel">
              <div class="kpi-title">Inventory details</div>
              <div id="k_inv_back" class="kpi-value">—</div>
              <div class="kpi-meta">Last sync: system</div>
            </div>
          </div>
        </div>
      </section>

      <!-- second KPI row -->
      <section class="kpi-row mt-3">
        <div class="kpi-card">
          <div class="kpi-card-inner">
            <div class="kpi-front panel"><div class="kpi-title">Health Risk %</div><div id="k_risk" class="kpi-value">—</div><div class="kpi-meta">Overall health risk</div></div>
            <div class="kpi-back panel"><div class="kpi-title">Health risk details</div><div id="k_risk_back" class="kpi-value">—</div><div class="kpi-meta">High risk barns listed</div></div>
          </div>
        </div>

        <div class="kpi-card">
          <div class="kpi-card-inner">
            <div class="kpi-front panel"><div class="kpi-title">Biological Asset Value</div><div id="k_bio" class="kpi-value">—</div><div class="kpi-meta">Market valuation estimate</div></div>
            <div class="kpi-back panel"><div class="kpi-title">Asset breakdown</div><div id="k_bio_back" class="kpi-value">—</div><div class="kpi-meta">Includes depreciation</div></div>
          </div>
        </div>

        <div class="kpi-card">
          <div class="kpi-card-inner">
            <div class="kpi-front panel"><div class="kpi-title">Expected Selling Date</div><div id="k_sell" class="kpi-value">—</div><div class="kpi-meta">Next expected sale</div></div>
            <div class="kpi-back panel"><div class="kpi-title">Selling plan</div><div id="k_sell_back" class="kpi-value">—</div><div class="kpi-meta">Lots and estimates</div></div>
          </div>
        </div>

        <div class="kpi-card">
          <div class="kpi-card-inner">
            <div class="kpi-front panel"><div class="kpi-title">Profit/Loss per Lot</div><div id="k_pl" class="kpi-value">—</div><div class="kpi-meta">Sample lot</div></div>
            <div class="kpi-back panel"><div class="kpi-title">PL Details</div><div id="k_pl_back" class="kpi-value">—</div><div class="kpi-meta">Lot breakdown</div></div>
          </div>
        </div>
      </section>

      <!-- AI Panels & Visuals -->
      <div class="row mt-4" style="display:grid;grid-template-columns:1fr 480px;gap:18px;">
        <div>
          <div class="panel">
            <h5>Health Risk Heatmap</h5>
            <div id="heatmap" class="heatbox mt-2"></div>
            <div class="small-muted mt-2">Color indicates health risk (green low → red high). Hover for details.</div>
          </div>

          <div class="panel mt-3">
            <h5>Alerts</h5>
            <div id="alerts"></div>
          </div>

          <div class="panel mt-3">
            <h5>Trip Delays Predicted</h5>
            <ul id="tripList" class="small-list"></ul>
          </div>
        </div>

        <div>
          <div class="panel">
            <h5>Weight Gain: Actual vs Predicted</h5>
            <canvas id="weightChart" height="180"></canvas>
          </div>

          <div class="panel mt-3">
            <h5>Feed Usage vs Ideal</h5>
            <canvas id="feedChart" height="120"></canvas>
          </div>

        </div>
      </div>

      <!-- Bottom small charts -->
      <div class="charts-grid mt-3">
        <div class="panel text-center"><h6>Mortality Share</h6><canvas id="donutMort" height="140"></canvas></div>
        <div class="panel text-center"><h6>Inventory Trend</h6><canvas id="trendInv" height="140"></canvas></div>
      </div>

    </main>

    <script>
      // helper
      const fmt = n => typeof n === 'number' ? n.toLocaleString() : n;

      async function loadKpis(){
        try{
          const res = await fetch('/api/kpis');
          const data = await res.json();
          document.getElementById('k_live').innerText = fmt(data.total_live_animals);
          document.getElementById('k_feed').innerText = '$' + fmt(data.total_feed_cost_today.toFixed(2));
          document.getElementById('k_mort').innerText = fmt(data.total_mortality_this_month);
          document.getElementById('k_inv').innerText = fmt(data.total_inventory);
          document.getElementById('k_risk').innerText = data.health_risk_percentage + '%';
          document.getElementById('k_bio').innerText = '$' + fmt(data.biological_asset_value.toFixed(2));
          document.getElementById('k_sell').innerText = data.expected_selling_date;
          const lot = data.profit_loss_per_lot?.[0];
          document.getElementById('k_pl').innerText = lot ? (lot.profit_loss>=0?'+':'') + '$' + fmt(lot.profit_loss) : '—';

          // back sides
          document.getElementById('k_live_back').innerText = fmt(data.total_live_animals);
          document.getElementById('k_feed_back').innerText = '$' + fmt(data.total_feed_cost_today.toFixed(2));
          document.getElementById('k_mort_back').innerText = fmt(data.total_mortality_this_month);
          document.getElementById('k_inv_back').innerText = fmt(data.total_inventory);
          document.getElementById('k_risk_back').innerText = data.health_risk_percentage + '%';
          document.getElementById('k_bio_back').innerText = '$' + fmt(data.biological_asset_value.toFixed(2));
          document.getElementById('k_sell_back').innerText = data.expected_selling_date;
          document.getElementById('k_pl_back').innerText = lot ? (lot.profit_loss>=0?'+':'') + '$' + fmt(lot.profit_loss) : '—';

        }catch(e){console.error('KPIS load error',e)}
      }

      function riskClass(v){
        if(v>=80) return 'risk-80';
        if(v>=60) return 'risk-60';
        if(v>=40) return 'risk-40';
        if(v>=20) return 'risk-20';
        return 'risk-0';
      }

      let weightChart, feedChart, donutChart, trendChart;

      async function loadAI(){
        try{
          const res = await fetch('/api/ai_insights');
          const d = await res.json();

          // heatmap
          const heat = document.getElementById('heatmap'); heat.innerHTML='';
          Object.entries(d.barn_health).forEach(([k,v])=>{
            const el = document.createElement('div');
            el.className = 'barn '+riskClass(v);
            el.style.minHeight='70px';
            el.innerHTML = `<div style="font-size:0.95rem">${k}</div><div style="font-size:0.8rem">Risk ${v}%</div>`;
            el.title = `${k} — Risk ${v}%`;
            heat.appendChild(el);
          });

          // alerts
          const alerts = document.getElementById('alerts'); alerts.innerHTML='';
          const high = Object.entries(d.barn_health).filter(([_,v])=>v>=60);
          if(high.length){
            const div = document.createElement('div'); div.className='alert alert-danger'; div.innerText = `High risk barns: ${high.map(x=>x[0]).join(', ')}`; alerts.appendChild(div);
          } else { const div = document.createElement('div'); div.className='alert alert-success'; div.innerText = 'No high risk barns detected.'; alerts.appendChild(div); }

          // weight chart
          const ctxW = document.getElementById('weightChart').getContext('2d');
          if(weightChart) weightChart.destroy();
          weightChart = new Chart(ctxW, { type:'line', data:{ labels:d.weight.labels, datasets:[{label:'Actual',data:d.weight.actual,fill:false,tension:0.3},{label:'Predicted',data:d.weight.predicted,fill:false,borderDash:[6,4],tension:0.3}]}, options:{plugins:{legend:{position:'top'}}} });

          // feed chart
          const ctxF = document.getElementById('feedChart').getContext('2d');
          if(feedChart) feedChart.destroy();
          feedChart = new Chart(ctxF,{ type:'bar', data:{ labels:d.feed.labels, datasets:[{label:'Actual Feed Usage',data:d.feed.actual},{label:'Ideal',data:d.feed.ideal}] }, options:{plugins:{legend:{position:'top'}}, scales:{y:{beginAtZero:true}} } });

          // forecast chart intentionally omitted here for brevity (can add later)

         // Donut mortality
  const ctxD = document.getElementById('donutMort').getContext('2d');
  if(donutChart) donutChart.destroy();
  const mortality = Math.max(1, Math.round(Math.random()*10));
  donutChart = new Chart(ctxD, {
    type: 'doughnut',
    data: {
      labels: ['Alive','Mortality'],
      datasets: [{ data: [1200, mortality] }]
    },
    options: {
      plugins: { legend: { position: 'bottom' } },
      responsive: true,          // let Chart.js handle scaling
      maintainAspectRatio: true, // keeps shape correct
      aspectRatio: 1             // 1 = square, smaller numbers = smaller chart
    }
  });

  // Inventory trend
  const ctxT = document.getElementById('trendInv').getContext('2d');
  if(trendChart) trendChart.destroy();
  const invData = Array.from({ length: 10 }, (_, i) => 4000 + Math.round(Math.sin(i/2)*80 + i*5));
  trendChart = new Chart(ctxT, {
    type: 'line',
    data: {
      labels: invData.map((_, i) => i+1),
      datasets: [{ label: 'Inventory', data: invData, fill: false, tension: 0.2 }]
    },
    options: {
      plugins: { legend: { display: false } },
      responsive: true,
      maintainAspectRatio: true,
      aspectRatio: 2 // wider chart
    }
  });
          // trips
          const tripList = document.getElementById('tripList'); tripList.innerHTML='';
          d.trip_delays.forEach(t=>{ const li = document.createElement('li'); li.innerText = `${t.trip_id}: ${t.predicted_delay_minutes}m — ${t.risk}`; tripList.appendChild(li); });

        }catch(e){console.error('AI load error',e)}
      }

      // initial load
      loadKpis(); loadAI();
      // periodic refresh
      setInterval(()=>{ loadKpis(); loadAI(); }, 60_000);
    </script>
  </body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(TEMPLATE, now=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

if __name__ == '__main__':
    app.run(debug=True)


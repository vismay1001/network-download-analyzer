import pandas as pd
import json
import os
from datetime import datetime

LOG_FILE = "download_log.csv"
DASHBOARD_FILE = "dashboard.html"

def generate_dashboard(log_file=LOG_FILE):
    if not os.path.exists(log_file):
        _write_empty_dashboard()
        return

    df = pd.read_csv(log_file)
    df_valid = df[df["speed_mbs"] > 0].copy()

    if df_valid.empty:
        _write_empty_dashboard()
        return

    # ── Stats ──────────────────────────────────────────────────
    avg_speed    = round(df_valid["speed_mbs"].mean(), 2)
    max_speed    = round(df_valid["speed_mbs"].max(), 2)
    min_speed    = round(df_valid["speed_mbs"].min(), 2)
    total        = len(df_valid)
    errors       = len(df[df["speed_mbs"] == 0])

    hourly_avg   = df_valid.groupby("hour")["speed_mbs"].mean().round(2)
    busiest_hour = int(hourly_avg.idxmin())
    fastest_hour = int(hourly_avg.idxmax())

    hours_labels = list(range(24))
    hours_data   = [round(float(hourly_avg[h]), 2) if h in hourly_avg.index else None for h in hours_labels]

    size_avg    = df_valid.groupby("size_label")["speed_mbs"].mean().round(2)
    size_labels = list(size_avg.index)
    size_data   = [float(x) for x in size_avg.values]

    # ── Best and Worst single downloads ────────────────────────
    best  = df_valid.loc[df_valid["speed_mbs"].idxmax()]
    worst = df_valid.loc[df_valid["speed_mbs"].idxmin()]

    best_speed    = best["speed_mbs"]
    best_size     = best["size_label"]
    best_time     = best["timestamp"]
    best_hour     = int(best["hour"])
    best_duration = best["duration_sec"]

    worst_speed    = worst["speed_mbs"]
    worst_size     = worst["size_label"]
    worst_time     = worst["timestamp"]
    worst_hour     = int(worst["hour"])
    worst_duration = worst["duration_sec"]

    # ── Recent 10 rows ─────────────────────────────────────────
    recent = df_valid.tail(10).iloc[::-1][
        ["timestamp", "hour", "size_label", "speed_mbs", "duration_sec"]
    ].to_dict("records")

    updated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    rows_html = ""
    for r in recent:
        size  = r["size_label"]
        spd   = r["speed_mbs"]
        bar_w = int((spd / max(max_speed, 1)) * 80)
        rows_html += (
            f"<tr>"
            f"<td>{r['timestamp']}</td>"
            f"<td>{int(r['hour']):02d}:00</td>"
            f"<td><span class='badge badge-{size.lower()}'>{size}</span></td>"
            f"<td><div class='speed-bar'><div class='bar' style='width:{bar_w}px'></div><span>{spd}</span></div></td>"
            f"<td>{r['duration_sec']}</td>"
            f"</tr>"
        )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>Network Download Analyzer</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: 'Segoe UI', sans-serif; background: #0f1117; color: #e0e0e0; }}
header {{ background: linear-gradient(135deg, #1a237e, #0288d1); padding: 24px 40px; }}
header h1 {{ font-size: 1.5rem; font-weight: 700; color: #fff; }}
header p {{ font-size: 0.82rem; color: #bbdefb; margin-top: 4px; }}
.container {{ max-width: 1200px; margin: 0 auto; padding: 24px; }}
.cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 14px; margin-bottom: 24px; }}
.card {{ background: #1e2130; border-radius: 10px; padding: 18px; border-left: 4px solid #0288d1; }}
.card.green {{ border-color: #00c853; }}
.card.red {{ border-color: #ff1744; }}
.card.yellow {{ border-color: #ffd600; }}
.card.purple {{ border-color: #aa00ff; }}
.card label {{ font-size: 0.72rem; color: #90a4ae; text-transform: uppercase; letter-spacing: 1px; }}
.card .val {{ font-size: 1.9rem; font-weight: 700; margin-top: 4px; color: #fff; }}
.card .unit {{ font-size: 0.78rem; color: #78909c; }}
.charts {{ display: grid; grid-template-columns: 2fr 1fr; gap: 18px; margin-bottom: 24px; }}
@media (max-width: 768px) {{ .charts {{ grid-template-columns: 1fr; }} }}
.chart-box {{ background: #1e2130; border-radius: 10px; padding: 18px; }}
.chart-box h2 {{ font-size: 0.82rem; color: #90caf9; margin-bottom: 14px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; }}
.chart-wrap {{ position: relative; height: 250px; }}
.highlights {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 24px; }}
@media (max-width: 600px) {{ .highlights {{ grid-template-columns: 1fr; }} }}
.highlight {{ background: #1e2130; border-radius: 10px; padding: 16px 18px; display: flex; align-items: center; gap: 14px; }}
.highlight .icon {{ font-size: 2rem; min-width: 40px; text-align: center; }}
.highlight .info label {{ font-size: 0.72rem; color: #90a4ae; text-transform: uppercase; }}
.highlight .info .big {{ font-size: 1.4rem; font-weight: 700; color: #fff; }}
.highlight .info small {{ font-size: 0.78rem; color: #78909c; }}
.bestworst {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 24px; }}
@media (max-width: 600px) {{ .bestworst {{ grid-template-columns: 1fr; }} }}
.bw-card {{ background: #1e2130; border-radius: 10px; padding: 18px 20px; }}
.bw-card.best {{ border-top: 3px solid #00c853; }}
.bw-card.worst {{ border-top: 3px solid #ff1744; }}
.bw-card h3 {{ font-size: 0.78rem; text-transform: uppercase; letter-spacing: 1px; font-weight: 700; margin-bottom: 14px; }}
.bw-card.best h3 {{ color: #00c853; }}
.bw-card.worst h3 {{ color: #ff1744; }}
.bw-row {{ display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #252a3d; font-size: 0.87rem; }}
.bw-row:last-child {{ border-bottom: none; }}
.bw-row .lbl {{ color: #78909c; }}
.bw-row .val {{ color: #fff; font-weight: 600; }}
.bw-card.best .speed {{ color: #00c853; font-size: 1.15rem; }}
.bw-card.worst .speed {{ color: #ff1744; font-size: 1.15rem; }}
.table-box {{ background: #1e2130; border-radius: 10px; padding: 18px; overflow-x: auto; margin-bottom: 24px; }}
.table-box h2 {{ font-size: 0.82rem; color: #90caf9; margin-bottom: 14px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 0.86rem; }}
th {{ text-align: left; color: #78909c; font-weight: 600; padding: 8px 12px; border-bottom: 1px solid #2a2f45; font-size: 0.75rem; text-transform: uppercase; }}
td {{ padding: 9px 12px; border-bottom: 1px solid #1a1f30; }}
tr:last-child td {{ border-bottom: none; }}
tr:hover td {{ background: #252a3d; }}
.badge {{ display: inline-block; padding: 2px 10px; border-radius: 20px; font-size: 0.73rem; font-weight: 600; }}
.badge-1mb {{ background: #1a237e44; color: #90caf9; }}
.badge-5mb {{ background: #00695c44; color: #80cbc4; }}
.badge-10mb {{ background: #e6510044; color: #ffcc02; }}
.speed-bar {{ display: flex; align-items: center; gap: 8px; }}
.speed-bar .bar {{ height: 6px; border-radius: 3px; background: linear-gradient(90deg, #0288d1, #00c853); min-width: 4px; }}
footer {{ text-align: center; padding: 16px; color: #37474f; font-size: 0.76rem; }}
</style>
</head>
<body>
<header>
  <h1>&#127760; Automated Network Download Analyzer</h1>
  <p>Last updated: {updated} &nbsp;|&nbsp; Reload page to refresh</p>
</header>
<div class="container">

  <div class="cards">
    <div class="card"><label>Total Downloads</label><div class="val">{total}</div><div class="unit">successful readings</div></div>
    <div class="card green"><label>Max Speed</label><div class="val">{max_speed}</div><div class="unit">MB/s</div></div>
    <div class="card yellow"><label>Avg Speed</label><div class="val">{avg_speed}</div><div class="unit">MB/s</div></div>
    <div class="card red"><label>Min Speed</label><div class="val">{min_speed}</div><div class="unit">MB/s</div></div>
    <div class="card purple"><label>Errors</label><div class="val">{errors}</div><div class="unit">failed downloads</div></div>
  </div>

  <div class="charts">
    <div class="chart-box">
      <h2>&#128200; Hourly Average Speed (MB/s)</h2>
      <div class="chart-wrap"><canvas id="hourlyChart"></canvas></div>
    </div>
    <div class="chart-box">
      <h2>&#128190; Speed by File Size</h2>
      <div class="chart-wrap"><canvas id="sizeChart"></canvas></div>
    </div>
  </div>

  <div class="highlights">
    <div class="highlight">
      <div class="icon">&#128308;</div>
      <div class="info">
        <label>Busiest Hour (Most Congested)</label>
        <div class="big">{busiest_hour:02d}:00</div>
        <small>Avg {hourly_avg[busiest_hour]:.2f} MB/s — worst time to use network</small>
      </div>
    </div>
    <div class="highlight">
      <div class="icon">&#128994;</div>
      <div class="info">
        <label>Fastest Hour (Least Congested)</label>
        <div class="big">{fastest_hour:02d}:00</div>
        <small>Avg {hourly_avg[fastest_hour]:.2f} MB/s — best time to use network</small>
      </div>
    </div>
  </div>

  <div class="bestworst">
    <div class="bw-card best">
      <h3>&#9650; Best Single Download</h3>
      <div class="bw-row"><span class="lbl">Speed</span><span class="val speed">{best_speed} MB/s</span></div>
      <div class="bw-row"><span class="lbl">File Size</span><span class="val">{best_size}</span></div>
      <div class="bw-row"><span class="lbl">At Hour</span><span class="val">{best_hour:02d}:00</span></div>
      <div class="bw-row"><span class="lbl">Timestamp</span><span class="val">{best_time}</span></div>
      <div class="bw-row"><span class="lbl">Duration</span><span class="val">{best_duration}s</span></div>
    </div>
    <div class="bw-card worst">
      <h3>&#9660; Worst Single Download</h3>
      <div class="bw-row"><span class="lbl">Speed</span><span class="val speed">{worst_speed} MB/s</span></div>
      <div class="bw-row"><span class="lbl">File Size</span><span class="val">{worst_size}</span></div>
      <div class="bw-row"><span class="lbl">At Hour</span><span class="val">{worst_hour:02d}:00</span></div>
      <div class="bw-row"><span class="lbl">Timestamp</span><span class="val">{worst_time}</span></div>
      <div class="bw-row"><span class="lbl">Duration</span><span class="val">{worst_duration}s</span></div>
    </div>
  </div>

  <div class="table-box">
    <h2>&#128203; Recent Download Activity</h2>
    <table>
      <thead>
        <tr><th>Timestamp</th><th>Hour</th><th>File Size</th><th>Speed (MB/s)</th><th>Duration (s)</th></tr>
      </thead>
      <tbody>{rows_html}</tbody>
    </table>
  </div>

</div>
<footer>Automated Network Download Analyzer &nbsp;|&nbsp; Python + TCP &nbsp;|&nbsp; Computer Networks Mini Project</footer>

<script>
const hourLabels = {json.dumps([f"{h:02d}:00" for h in hours_labels])};
const hourData   = {json.dumps(hours_data)};
const sizeLabels = {json.dumps(size_labels)};
const sizeData   = {json.dumps(size_data)};
const busiest    = {busiest_hour};
const fastest    = {fastest_hour};

new Chart(document.getElementById('hourlyChart').getContext('2d'), {{
  type: 'bar',
  data: {{
    labels: hourLabels,
    datasets: [{{
      label: 'Avg Speed (MB/s)',
      data: hourData,
      backgroundColor: hourLabels.map((_, i) =>
        i === busiest ? 'rgba(255,23,68,0.85)' :
        i === fastest ? 'rgba(0,200,83,0.85)' : 'rgba(2,136,209,0.7)'),
      borderRadius: 4,
      borderSkipped: false
    }}]
  }},
  options: {{
    responsive: true, maintainAspectRatio: false,
    plugins: {{ legend: {{ display: false }} }},
    scales: {{
      x: {{ ticks: {{ color: '#78909c', font: {{ size: 10 }}, maxRotation: 45 }}, grid: {{ color: '#1a1f30' }} }},
      y: {{ ticks: {{ color: '#78909c' }}, grid: {{ color: '#1a1f30' }}, title: {{ display: true, text: 'MB/s', color: '#78909c' }} }}
    }}
  }}
}});

new Chart(document.getElementById('sizeChart').getContext('2d'), {{
  type: 'doughnut',
  data: {{
    labels: sizeLabels,
    datasets: [{{ data: sizeData, backgroundColor: ['#90caf9','#80cbc4','#ffcc02'], borderWidth: 2, borderColor: '#1e2130' }}]
  }},
  options: {{
    responsive: true, maintainAspectRatio: false,
    plugins: {{
      legend: {{ position: 'bottom', labels: {{ color: '#90a4ae', font: {{ size: 11 }}, padding: 14 }} }},
      tooltip: {{ callbacks: {{ label: ctx => ` ${{ctx.label}}: ${{ctx.parsed}} MB/s avg` }} }}
    }}
  }}
}});
</script>
</body>
</html>"""

    with open(DASHBOARD_FILE, "w", encoding="utf-8") as f:
        f.write(html)


def _write_empty_dashboard():
    html = """<!DOCTYPE html>
<html><head><meta charset="UTF-8"/>
<title>Network Analyzer</title>
<style>
  body { background:#0f1117; color:#e0e0e0; font-family:'Segoe UI',sans-serif;
         display:flex; align-items:center; justify-content:center; height:100vh; }
  .box { text-align:center; }
  h1 { font-size:1.4rem; color:#90caf9; }
  p  { color:#78909c; margin-top:10px; }
</style></head>
<body><div class="box">
  <h1>&#9203; Waiting for first download...</h1>
  <p>Run <code>python main.py</code> then reload this page.</p>
</div></body></html>"""
    with open(DASHBOARD_FILE, "w") as f:
        f.write(html)

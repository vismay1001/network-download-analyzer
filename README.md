Automated Network Download Analyzer

A Python tool I built for my Computer Networks mini project. 
It downloads a test file every hour for 24 hours and tracks 
how internet speed changes throughout the day.

The Idea

Internet speed isn't the same all day. This tool figures out 
exactly when your network is most congested and when it's fastest 
by silently running in the background and measuring speed every hour.

What It Does

- Runs for 24 hours, one download per hour
- Uses 3 different file sizes (1MB, 5MB, 10MB) rotating each hour
- Logs every reading to a CSV with timestamp and speed
- Updates an HTML dashboard after each download
- At the end tells you the busiest and fastest hour

Files
```
├── main.py          → run this to start
├── downloader.py    → does the actual download and speed calc
├── logger.py        → saves to CSV
├── scheduler.py     → handles the hourly timing
├── analyzer.py      → crunches the numbers
├── dashboard.py     → builds the HTML dashboard
├── report.py        → writes the final report
└── requirements.txt
```

Setup
```
pip install -r requirements.txt
```

Running It

Quick test (5 downloads, 1 per minute):
```
python main.py --test
```

Full run:
```
python main.py
```

Output

- `dashboard.html` — open this in your browser while it runs
- `download_log.csv` — all the raw data
- `network_report.txt` — summary at the end

How Speed is Calculated
```
Speed (MB/s) = bytes downloaded ÷ seconds taken ÷ 1024 ÷ 1024
```

Files are pulled from speedtest.tele2.net over TCP.

Built With

Python 3 — requests, schedule, pandas, matplotlib, Chart.js

"""
Usage:
  Normal 24-hour run:
    python main.py

  Quick test (every 1 minute for 5 readings):
    python main.py --test
"""

import sys
from scheduler import start_scheduler
from analyzer import analyze
from report import generate_report
from dashboard import generate_dashboard

def main():
    test_mode = "--test" in sys.argv

    if test_mode:
        print("="*50)
        print("  TEST MODE — 1 download/min for 5 minutes")
        print("  Open dashboard.html in your browser!")
        print("="*50)
        start_scheduler(hours=0.083, interval_minutes=1)
    else:
        print("="*50)
        print("  AUTOMATED NETWORK DOWNLOAD ANALYZER v2")
        print("  24 hours | Rotating file sizes | Dashboard")
        print("  Open dashboard.html in your browser!")
        print("="*50)
        start_scheduler(hours=24, interval_minutes=60)

    print("\nFinalizing analysis...\n")
    analyze()
    generate_report()
    generate_dashboard()

    print("\nAll done! Check:")
    print("  - dashboard.html         (open in browser)")
    print("  - download_log.csv       (raw data)")
    print("  - network_report.txt     (text report)")

if __name__ == "__main__":
    main()

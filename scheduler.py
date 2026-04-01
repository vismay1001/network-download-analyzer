import schedule
import time
from datetime import datetime
from downloader import download_file
from logger import log_result
from dashboard import generate_dashboard

hour_index = 0  # Tracks which hour we're on (0-23)

def job():
    global hour_index
    print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] "
          f"Hour {hour_index} — Starting download...")

    result = download_file(hour_index)
    log_result(result, hour_index)

    # Regenerate dashboard after every download
    generate_dashboard()
    print(f"Dashboard updated.")

    hour_index += 1

def start_scheduler(hours=24, interval_minutes=60):
    """
    Runs the download job immediately, then every interval_minutes.
    Stops after `hours` hours.
    """
    job()  # Run immediately

    schedule.every(interval_minutes).minutes.do(job)

    start_time    = time.time()
    total_seconds = hours * 3600

    print(f"\nScheduler running — every {interval_minutes} min for {hours} hours.")
    print("Dashboard: open dashboard.html in your browser.\n")

    while True:
        schedule.run_pending()
        if (time.time() - start_time) >= total_seconds:
            print(f"\n{hours} hours complete. Stopping.")
            break
        time.sleep(1)

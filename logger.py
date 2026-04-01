import csv
import os
from datetime import datetime

LOG_FILE = "download_log.csv"

def log_result(result, hour_index):
    """
    Appends a download result to the CSV log.
    Includes file size label for multi-size analysis.
    """
    file_exists = os.path.exists(LOG_FILE)

    with open(LOG_FILE, "a", newline="") as f:
        fieldnames = ["timestamp", "hour", "size_label", "duration_sec", "bytes", "speed_mbs", "error"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        writer.writerow({
            "timestamp":    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "hour":         datetime.now().hour,
            "size_label":   result["size_label"],
            "duration_sec": result["duration"],
            "bytes":        result["bytes"],
            "speed_mbs":    result["speed_mbs"],
            "error":        result.get("error") or ""
        })

    if result["error"]:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] ERROR ({result['size_label']}): {result['error']}")
    else:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] "
              f"Hour {hour_index:02d} | File: {result['size_label']:5s} | "
              f"Speed: {result['speed_mbs']:6.2f} MB/s | "
              f"Duration: {result['duration']}s | Logged.")

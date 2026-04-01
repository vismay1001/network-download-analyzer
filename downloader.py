import requests
import time

# Rotating file sizes — cycles through these every hour
# Using reliable public test files
FILE_SIZES = [
    {"label": "1MB",  "url": "http://speedtest.tele2.net/1MB.zip"},
    {"label": "5MB",  "url": "http://speedtest.tele2.net/5MB.zip"},
    {"label": "10MB", "url": "http://speedtest.tele2.net/10MB.zip"},
    {"label": "1MB",  "url": "http://speedtest.tele2.net/1MB.zip"},
    {"label": "5MB",  "url": "http://speedtest.tele2.net/5MB.zip"},
    {"label": "10MB", "url": "http://speedtest.tele2.net/10MB.zip"},
    {"label": "1MB",  "url": "http://speedtest.tele2.net/1MB.zip"},
    {"label": "5MB",  "url": "http://speedtest.tele2.net/5MB.zip"},
    {"label": "10MB", "url": "http://speedtest.tele2.net/10MB.zip"},
    {"label": "1MB",  "url": "http://speedtest.tele2.net/1MB.zip"},
    {"label": "5MB",  "url": "http://speedtest.tele2.net/5MB.zip"},
    {"label": "10MB", "url": "http://speedtest.tele2.net/10MB.zip"},
    {"label": "1MB",  "url": "http://speedtest.tele2.net/1MB.zip"},
    {"label": "5MB",  "url": "http://speedtest.tele2.net/5MB.zip"},
    {"label": "10MB", "url": "http://speedtest.tele2.net/10MB.zip"},
    {"label": "1MB",  "url": "http://speedtest.tele2.net/1MB.zip"},
    {"label": "5MB",  "url": "http://speedtest.tele2.net/5MB.zip"},
    {"label": "10MB", "url": "http://speedtest.tele2.net/10MB.zip"},
    {"label": "1MB",  "url": "http://speedtest.tele2.net/1MB.zip"},
    {"label": "5MB",  "url": "http://speedtest.tele2.net/5MB.zip"},
    {"label": "10MB", "url": "http://speedtest.tele2.net/10MB.zip"},
    {"label": "1MB",  "url": "http://speedtest.tele2.net/1MB.zip"},
    {"label": "5MB",  "url": "http://speedtest.tele2.net/5MB.zip"},
    {"label": "10MB", "url": "http://speedtest.tele2.net/10MB.zip"},
]  # 24 entries — one per hour

def download_file(hour_index):
    """
    Downloads the file corresponding to the given hour index.
    Rotates through FILE_SIZES list across 24 hours.
    Returns dict with speed, size label, bytes, duration, error.
    """
    file_info = FILE_SIZES[hour_index % len(FILE_SIZES)]
    url        = file_info["url"]
    size_label = file_info["label"]

    try:
        start_time = time.time()

        response = requests.get(url, stream=True, timeout=120)
        response.raise_for_status()

        total_bytes = 0
        chunk_size  = 1024  # 1KB chunks

        for chunk in response.iter_content(chunk_size=chunk_size):
            if chunk:
                total_bytes += len(chunk)

        end_time  = time.time()
        duration  = end_time - start_time
        speed_mbs = (total_bytes / duration) / (1024 * 1024)

        return {
            "size_label": size_label,
            "duration":   round(duration, 2),
            "bytes":      total_bytes,
            "speed_mbs":  round(speed_mbs, 2),
            "error":      None
        }

    except Exception as e:
        return {
            "size_label": size_label,
            "duration":   0,
            "bytes":      0,
            "speed_mbs":  0,
            "error":      str(e)
        }

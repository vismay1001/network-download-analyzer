import pandas as pd
from datetime import datetime

LOG_FILE = "download_log.csv"

def generate_report(log_file=LOG_FILE):
    df = pd.read_csv(log_file)
    df_valid  = df[df["speed_mbs"] > 0]
    df_errors = df[df["speed_mbs"] == 0]

    if df_valid.empty:
        print("No valid data.")
        return

    hourly_avg   = df_valid.groupby("hour")["speed_mbs"].mean()
    avg_speed    = df_valid["speed_mbs"].mean()
    max_speed    = df_valid["speed_mbs"].max()
    min_speed    = df_valid["speed_mbs"].min()
    busiest_hour = hourly_avg.idxmin()
    fastest_hour = hourly_avg.idxmax()

    hourly_table = ""
    for hour, speed in hourly_avg.items():
        bar  = "█" * int(speed)
        flag = " <- BUSIEST" if hour == busiest_hour else (" <- FASTEST" if hour == fastest_hour else "")
        hourly_table += f"  {hour:02d}:00  |  {speed:6.2f} MB/s  |  {bar}{flag}\n"

    size_table = ""
    size_avg = df_valid.groupby("size_label")["speed_mbs"].mean()
    for size, spd in size_avg.items():
        size_table += f"  {size:5s}  ->  {spd:.2f} MB/s avg\n"

    report = f"""
+--------------------------------------------------+
|     AUTOMATED NETWORK DOWNLOAD ANALYZER          |
|              ANALYSIS REPORT                     |
+--------------------------------------------------+

Generated   : {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

SUMMARY
-------
  Total Successful Downloads : {len(df_valid)}
  Failed Downloads           : {len(df_errors)}
  Average Speed              : {avg_speed:.2f} MB/s
  Maximum Speed              : {max_speed:.2f} MB/s
  Minimum Speed              : {min_speed:.2f} MB/s

CONGESTION ANALYSIS
-------------------
  Busiest Hour : {busiest_hour:02d}:00 - {busiest_hour+1:02d}:00  ({hourly_avg[busiest_hour]:.2f} MB/s)
  Fastest Hour : {fastest_hour:02d}:00 - {fastest_hour+1:02d}:00  ({hourly_avg[fastest_hour]:.2f} MB/s)

SPEED BY FILE SIZE
------------------
{size_table}
HOURLY BREAKDOWN
----------------
  Hour   |   Speed      |  Visual
  -------|--------------|------------------------------
{hourly_table}
CONCLUSION
----------
  Peak congestion at {busiest_hour:02d}:00.
  Best time for high-bandwidth tasks: {fastest_hour:02d}:00.
  Overall average: {avg_speed:.2f} MB/s across {len(df_valid)} readings.

+--------------------------------------------------+
"""
    print(report)
    with open("network_report.txt", "w") as f:
        f.write(report)
    print("Report saved as network_report.txt")

import pandas as pd

LOG_FILE = "download_log.csv"

def analyze(log_file=LOG_FILE):
    df = pd.read_csv(log_file)
    df_valid = df[df["speed_mbs"] > 0].copy()

    if df_valid.empty:
        print("No valid data to analyze.")
        return df

    hourly_avg   = df_valid.groupby("hour")["speed_mbs"].mean()
    avg_speed    = df_valid["speed_mbs"].mean()
    max_speed    = df_valid["speed_mbs"].max()
    min_speed    = df_valid["speed_mbs"].min()
    busiest_hour = hourly_avg.idxmin()
    fastest_hour = hourly_avg.idxmax()

    print("\n" + "="*45)
    print("        NETWORK ANALYSIS SUMMARY")
    print("="*45)
    print(f"  Total Readings   : {len(df_valid)}")
    print(f"  Average Speed    : {avg_speed:.2f} MB/s")
    print(f"  Maximum Speed    : {max_speed:.2f} MB/s")
    print(f"  Minimum Speed    : {min_speed:.2f} MB/s")
    print("-"*45)
    print(f"  Busiest Hour     : {busiest_hour:02d}:00 ({hourly_avg[busiest_hour]:.2f} MB/s)")
    print(f"  Fastest Hour     : {fastest_hour:02d}:00 ({hourly_avg[fastest_hour]:.2f} MB/s)")
    print("="*45)

    # Per file size breakdown
    print("\n  Speed by File Size:")
    size_avg = df_valid.groupby("size_label")["speed_mbs"].mean()
    for size, spd in size_avg.items():
        print(f"    {size:5s}  →  {spd:.2f} MB/s avg")

    return df_valid

from pathlib import Path
import pandas as pd

path = Path("03.5_SFP_other_precip/BNRI1.2026-09-16.csv")  # change folder if needed
out_path = path.parent / "clean" / f"{path.stem}_hourly.csv"
out_path.parent.mkdir(parents=True, exist_ok=True)

# Skip "#" comment lines to find the header
with open(path, "r", encoding="utf-8-sig") as f:
    lines = f.readlines()
header_idx = next(i for i, line in enumerate(lines) if not line.lstrip().startswith("#"))

df = pd.read_csv(path, skiprows=header_idx, header=0)
df = df.iloc[1:].reset_index(drop=True)  # drop units row

df["Date_Time"] = pd.to_datetime(df["Date_Time"], errors="coerce", utc=True)
df["precip_mm"] = pd.to_numeric(df["precip_accum_one_hour_set_1"], errors="coerce")
df = df.dropna(subset=["Date_Time"]).sort_values("Date_Time")

# Keep one reading per hour (the one closest to the top of the hour)
df["hour"] = df["Date_Time"].dt.floor("h")
out = df.drop_duplicates(subset="hour", keep="first")
out = out.assign(Date_Time=out["hour"])[["Station_ID", "Date_Time", "precip_mm"]]

out.to_csv(out_path, index=False)
print(f"Saved {out_path}")
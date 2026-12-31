import numpy as np
import pandas as pd

# relative to the SouthForkPayette_SSN folder, so run the script from there
samples_path = "09_intermediate_sheets/final.csv"
precip_path = "03.5_SFP_other_precip/cleaned/LLGI1.2026-09-16_hourly.csv"

# ---- read data ----
samples = pd.read_csv(samples_path, dtype={"datetime": str})
precip = pd.read_csv(precip_path)

# ---- fix timezones ----
# Sample times are Boise local time, despite the "+00:00" label
naive = pd.to_datetime(samples["datetime"].str.replace(r"\+00:?00$", "", regex=True))
sample_utc = naive.dt.tz_localize(
    "America/Boise", ambiguous="NaT", nonexistent="shift_forward"
).dt.tz_convert("UTC")

# Precip times are true UTC
precip["Date_Time"] = pd.to_datetime(precip["Date_Time"], utc=True)
precip["precip_mm"] = precip["precip_mm"].fillna(0)

# ---- 48 hour precip, full hours only ----
# Each precip timestamp marks the START of its hour
record_start = precip["Date_Time"].min()
record_end = precip["Date_Time"].max() + pd.Timedelta(hours=1)

totals = []
for t in sample_utc:
    end = t.floor("h")                    # drop the sample's partial hour
    start = end - pd.Timedelta(hours=48)

    # no value if the time is missing or the window leaves the record
    if pd.isna(t) or start < record_start or end > record_end:
        totals.append(np.nan)
        continue

    in_window = (precip["Date_Time"] >= start) & (precip["Date_Time"] < end)
    totals.append(precip.loc[in_window, "precip_mm"].sum())

samples["warm_sp_48hr"] = np.round(totals, 3)

# ---- checks ----
print(samples["warm_sp_48hr"].describe())
print("NA count:", samples["warm_sp_48hr"].isna().sum())

if "precip_prev_48h" in samples.columns:
    print("Correlation with precip_prev_48h:",
          samples["warm_sp_48hr"].corr(samples["precip_prev_48h"]))

print("Precip timestep spacing:")
print(precip["Date_Time"].sort_values().diff().value_counts())

# ---- save (overwrites final_2) ----
samples.to_csv(samples_path, index=False)
# GAVI1.2026-09-13_hourly.csv -> Ranger -> SFP_Alder_Cr
# TR255.2026-09-13_hourly.csv -> TR255 -> SFP_DW, SFP_DW_AM
# BNRI1.2026-09-16_hourly.csv -> Banner -> Avalanche_Cr, GO_Cr, HP
# LLGI1.2026-09-16_hourly.csv -> Airstrip -> Warm_Sp, SH_Cr, Canyon_Cr_SFP, 
#      BJ_Cr, SFP_BJ, SFP_Chap, SFP_Wolf_Cr, Fox_Cr, SFP_Canyon_Cr, Camp_Cr, SFP_Wapiti, 

import pandas as pd
from pathlib import Path
from zoneinfo import ZoneInfo

folder = Path(".")
precip_folder = folder / "SFP precip data" / "cleaned"

station_files = {
    "Ranger": "GAVI1.2026-09-13_hourly.csv",
    "TR255": "TR255.2026-09-13_hourly.csv",
    "Banner": "BNRI1.2026-09-16_hourly.csv",
    "Airstrip": "LLGI1.2026-09-16_hourly.csv"
}

# Load sample dataset from main folder
samples = pd.read_csv(folder / "SSN_sample_dataset_copy.csv")

# Load precipitation data
precip = {}

for station, filename in station_files.items():
    df = pd.read_csv(precip_folder / filename)
    df["Date_Time"] = pd.to_datetime(df["Date_Time"], utc=True)
    df = df.sort_values("Date_Time")
    precip[station] = df

# Convert sample date + time to UTC
samples["sample_datetime"] = pd.to_datetime(
    samples["date"].astype(str) + " " + samples["time"].astype(str),
    errors="coerce"
)

samples["sample_datetime"] = (
    samples["sample_datetime"]
    .dt.tz_localize(
        ZoneInfo("America/Boise"),
        ambiguous="NaT",
        nonexistent="NaT"
    )
    .dt.tz_convert("UTC")
)

# Create rpecip columns
samples["2hr_precip_mm"] = pd.NA
samples["48hr_precip_mm"] = pd.NA

# Calculate precip for each sample
for i, row in samples.iterrows():
    station = row["ClimStation"]
    sample_time = row["sample_datetime"]

    if station not in precip or pd.isna(sample_time):
        continue

    df = precip[station]
    sample_hour = sample_time.floor("h")

    # Previous 2  hours full
    start_2hr = sample_hour - pd.Timedelta(hours=2)

    window_2hr = df[
        (df["Date_Time"] >= start_2hr) &
        (df["Date_Time"] < sample_hour)
    ]

    if len(window_2hr) > 0:
        samples.loc[i, "2hr_precip_mm"] = round(
            window_2hr["precip_mm"].sum(), 3
        )

    # Previous 48 hours
    start_48hr = sample_hour - pd.Timedelta(hours=48)

    window_48hr = df[
        (df["Date_Time"] >= start_48hr) &
        (df["Date_Time"] < sample_hour)
    ]

    if len(window_48hr) > 0:
        samples.loc[i, "48hr_precip_mm"] = round(
            window_48hr["precip_mm"].sum(), 3
        )

samples = samples.drop(columns=["sample_datetime"])

print(samples.head(50))
output_file = folder / "SSN_sample_dataset.csv"
samples.to_csv(output_file, index=False)

from pathlib import Path
import pandas as pd

input_dir = Path("SFP precip data")
output_dir = input_dir / "cleaned"
output_dir.mkdir(parents=True, exist_ok=True)
files = sorted(input_dir.glob("*.csv"))

for path in files:
    # Read file and find the actual header
    with open(path, "r", encoding="utf-8-sig") as f:
        lines = f.readlines()

    header_idx = next(
        i for i, line in enumerate(lines)
        if not line.lstrip().startswith("#")
    )

    df = pd.read_csv(path, skiprows=header_idx,header=0)
    df = df.iloc[1:].reset_index(drop=True) # drop units

    #find precip 
    precip_col = None

    for c in df.columns:
        if "precip_accum" in c.lower():
            precip_col = c
            break

    # clean data
    df["Date_Time"] = pd.to_datetime(df["Date_Time"],errors="coerce",utc=True)
    df[precip_col] = pd.to_numeric(df[precip_col],errors="coerce")
    df = (df.dropna(subset=["Date_Time"]).sort_values("Date_Time").reset_index(drop=True))

    station_id = df["Station_ID"].iloc[0]
    df["hour"] = df["Date_Time"].dt.floor("h") # converts 15 min to hour 

    #cumulative precip 
    if precip_col.lower() == "precip_accum_set_1":
        #get last cumulative reading at each hour 
        hourly = (df.groupby("hour", as_index=False)[precip_col].last())
        hourly = hourly.rename(columns={precip_col: "cum_precip_mm"})

        diffs = hourly["cum_precip_mm"].diff() # difference cumulative readings
        diffs.iloc[0] = 0.0 # first hour 
        reset_mask = diffs < 0
        diffs = diffs.where(~reset_mask, 0.0)

        hourly["precip_mm"] = diffs.round(3)
        hourly["reset_flag"] = reset_mask

        out = hourly.rename(columns={"hour": "Date_Time"})[["Date_Time", "precip_mm", "reset_flag"]]
        method = "diff-of-cumulative"


    else: # already hour precip 
        top_of_hour = df[df["Date_Time"].dt.minute == 0].copy()
        top_of_hour["hour"] = (top_of_hour["Date_Time"].dt.floor("h"))

        #hours w no top of hour reading
        have_hours = set(top_of_hour["hour"])
        all_hours = set(df["hour"])
        missing_hours = all_hours - have_hours

        if missing_hours:
            fallback = (df[df["hour"].isin(missing_hours)].groupby("hour", as_index=False).last())
            top_of_hour = pd.concat([top_of_hour, fallback],ignore_index=True)

        # remove duplicate and sort 
        top_of_hour = (top_of_hour.drop_duplicates(subset="hour").sort_values("hour"))

        out = (top_of_hour.rename(columns={"hour": "Date_Time", precip_col: "precip_mm"}
            )[["Date_Time", "precip_mm"]].reset_index(drop=True))
        method = "top-of-hour reading"

    #add station ID
    out.insert(0,"Station_ID",station_id)
   
    #save output
    out_path = output_dir / f"{path.stem}_hourly.csv"
    out.to_csv(out_path, index=False)

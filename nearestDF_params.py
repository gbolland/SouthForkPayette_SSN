import numpy as np
import pandas as pd

site_map = {
    "BJ_Cr": "BJC",
    "Warm_Sp": "WSC",
    "Canyon_Cr_SFP": "CNYC",
    "Camp_Cr": "CPC",
    "SFP_Alder_Cr": "SFP@AC",
    "SFP_Alder_Cr_AM": "SFP@AC",
    "SFP_DW": "SFP@DWR",
    "SFP_DW_AM": "SFP@DWR",
    "SFP_BJ": "SFP@BJC",
    "SFP_Chap": "SFP@CHC",
    "SFP_Wolf_Cr": "SFP@WC",
    "Fox_Cr": "FC",
    "SFP_Canyon_Cr": "SFP@CNYC",
    "SH_Cr": "SHC",
    "SFP_Wapiti": "SFP@WAP",
    "Bear_Cr": "BC",
    "GO_Cr": "GO",
    "Avalanche_Cr": "AC",
    "HP": "HP",
}

# decay scales: tune these (or compare a few in model selection)
TAU_DAYS = 90        # flow influence fades over ~3 months
TAU_DIST_M = 5000    # flow influence fades over ~5 km of stream

flows = pd.read_csv('06_debris_flows/site_debrisFlow_data.csv')
samples = pd.read_csv('09_intermediate_sheets/final.csv')

flows['flow_date'] = pd.to_datetime(flows['flow_date'], utc=True)
samples['datetime'] = pd.to_datetime(samples['datetime'], utc=True)

record_start = flows['flow_date'].min()
flows = flows.dropna(subset=['downstream_dist_m'])
flow_sites = set(flows['site'])
samples['flow_site'] = samples['site'].replace(site_map)

# ---------- raw columns (NaN where no flow; kept for reference/QA) ----------
samples['nearest_flow'] = pd.Series([None] * len(samples), dtype='object')
samples['nearest_flow_date'] = pd.Series([None] * len(samples), dtype='object')
for c in ['nearest_flow_days_before', 'nearest_flow_to_stream_m', 'nearest_flow_upstream_dist_m']:
    samples[c] = np.nan
samples['flow_status'] = 'flow_present'

# ---------- most recent flow before each sample (nearest in time) ----------
for i, row in samples.iterrows():
    if pd.isna(row['datetime']) or row['datetime'] < record_start:
        samples.loc[i, 'flow_status'] = 'before_record'
        continue
    if row['flow_site'] not in flow_sites:
        samples.loc[i, 'flow_status'] = 'site_not_in_flow_data'
        continue

    cand = flows[(flows['site'] == row['flow_site']) & (flows['flow_date'] < row['datetime'])]
    if cand.empty:
        samples.loc[i, 'flow_status'] = 'no_upstream_flow'
        continue

    # nearest in time; ties (same-day flows) broken by closest upstream distance
    latest = cand['flow_date'].max()
    best = cand[cand['flow_date'] == latest].sort_values('downstream_dist_m').iloc[0]

    samples.loc[i, 'nearest_flow'] = best['flow']
    samples.loc[i, 'nearest_flow_date'] = str(best['flow_date'].date())
    samples.loc[i, 'nearest_flow_days_before'] = (row['datetime'] - best['flow_date']).total_seconds() / 86400
    samples.loc[i, 'nearest_flow_to_stream_m'] = best['flow_to_stream_m']
    samples.loc[i, 'nearest_flow_upstream_dist_m'] = best['downstream_dist_m']

# ---------- model-ready columns: no NaN, 0 = "no flow effect" ----------
samples['has_upstream_flow'] = (samples['flow_status'] == 'flow_present').astype(int)
samples['flow_record_unknown'] = samples['flow_status'].isin(
    ['before_record', 'site_not_in_flow_data']).astype(int)

# inverse days since most recent upstream flow
samples['flow_recency'] = (1 / samples['nearest_flow_days_before']).fillna(0)

# inverse distance (m) downstream from the most recent flow
samples['flow_proximity'] = (1 / samples['nearest_flow_upstream_dist_m']).fillna(0)

samples = samples.drop(columns=['flow_site'])
samples.to_csv('09_intermediate_sheets/final_2.csv', index=False)


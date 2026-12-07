import pandas as pd 
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path 

# banner = pd.read_csv('banner precip/BNRI1.2026-10-01.csv')
banner_clean = pd.read_csv('03_banner_precip/clean/banner_precip_smoothed.csv')
samples = pd.read_csv('09_intermediate_sheets/SSN_sample_data_20260930_wDischarge.csv')
samples['datetime'] = (pd.to_datetime(samples['datetime'], utc=True).dt.tz_convert('America/Boise'))

# output_folder = Path("banner precip/clean")
# file_path = output_folder / 'banner_precip_clean.csv'
# banner['hourly_precip'] = banner['precip_accum_set_1'].diff()
# banner['hourly_precip'] = banner['hourly_precip'].clip(lower=0)
# banner['Date_Time'] = pd.to_datetime(banner['Date_Time'])
# output_folder.mkdir(parents=True, exist_ok=True)
# banner.to_csv(file_path, index=False)

# Banner: parse offset-aware timestamps and convert to local Idaho time
banner_clean['Date_Time'] = (pd.to_datetime(banner_clean['Date_Time'], utc=True).dt.tz_convert('America/Boise'))
#exclude flagged values 

precip = banner_clean.sort_values('Date_Time').set_index('Date_Time')['hourly_precip_cm']

def precip_prior(t, hours):
    if pd.isna(t):
        return np.nan
    mask = (precip.index > t - pd.Timedelta(hours=hours)) & (precip.index <= t)
    return precip[mask].sum(min_count=1)   # NaN if there's no data in the window

samples['precip_prev_2h']  = samples['datetime'].apply(lambda t: precip_prior(t, 2))
samples['precip_prev_48h'] = samples['datetime'].apply(lambda t: precip_prior(t, 48))

samples.to_csv('09_intermediate_sheets/sample_data_with_precip.csv', index=False)



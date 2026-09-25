import pandas as pd
import numpy as np
from dataretrieval import waterdata
import matplotlib.pyplot as plt 

discharge = pd.read_csv('SFP_Lowman_Discharge.csv')
samples = pd.read_csv('SSN_sample_dataset.csv')
discharge = discharge.sort_values('time')
samples = samples.sort_values('time')

samples = samples[~samples.isin([-9999,'-9999']).any(axis=1)].copy()

#standardize time 
t = (samples['time'].astype(str).str.strip().str.replace(':', '', regex=False).str.zfill(4))
samples['time'] = t.str[:2] + ':' + t.str[2:]   

#convert to datetime
samples['datetime'] = pd.to_datetime(samples['date'] +' '+ samples['time'], format='%m/%d/%y %H:%M')

# discharge as utc keep the overlap 
discharge['time'] = pd.to_datetime(discharge['time'], utc=True)
discharge['value'] = pd.to_numeric(discharge['value'], errors='coerce')
discharge = (
    discharge[['time', 'value']]
    .rename(columns={'time': 'discharge_time', 'value': 'Discharge(cfs)'})
    .dropna(subset=['discharge_time'])
    .sort_values('discharge_time')
)
samples = samples.dropna(subset=['datetime']).copy()
samples['datetime_utc'] = (
    samples['datetime']
    .dt.tz_localize('America/Boise', ambiguous=False, nonexistent='shift_forward')
    .dt.tz_convert('UTC')
)
samples = samples.sort_values('datetime_utc')

# Nearest discahrge to each sample 
synced_df = pd.merge_asof(
    samples, discharge, left_on='datetime_utc', right_on='discharge_time',
    direction='nearest', tolerance=pd.Timedelta(minutes=15),
)

sites = ['SFP_Alder_Cr', 'SFP_Alder_Cr_AM']
synced_df.loc[~synced_df['site'].isin(sites), 'Discharge(cfs)'] = np.nan

synced_df = synced_df.sort_values('sample_num')

synced_df = synced_df.drop(columns=['discharge_time','datetime_utc'])

synced_df.to_csv('SSN_sample_dataset.csv')
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

d = pd.Timestamp

df = pd.read_csv('09_intermediate_sheets/final.csv')
swe = pd.read_csv('03_banner_precip/bannerSummitSWE.csv')
swe['Date'] = pd.to_datetime(swe['Date'])

# UTC timestamps -> Boise local calendar date (tz-naive)
df['datetime'] = pd.to_datetime(df['datetime'], utc=True)
obs_date = df['datetime'].dt.tz_convert('America/Boise').dt.tz_localize(None).dt.normalize()

conditions = [
    # WY2025
    (obs_date >= d('2024-10-31')) & (obs_date <  d('2025-03-25')),
    (obs_date >= d('2025-03-25')) & (obs_date <= d('2025-05-21')),
    # WY2026
    (obs_date >= d('2025-10-25')) & (obs_date <  d('2026-03-17')),
    (obs_date >= d('2026-03-17')) & (obs_date <= d('2026-05-15')),
]
choices = ['winter', 'snowmelt', 'winter', 'snowmelt']
df['season'] = np.select(conditions, choices, default='summer')

winter_samples   = df[df['season'] == 'winter'].copy()
snowmelt_samples = df[df['season'] == 'snowmelt'].copy()
summer_samples   = df[df['season'] == 'summer'].copy()

# --- plot: SSC (scatter) vs Banner Summit air temperature ---
fig, ax = plt.subplots(figsize=(12, 6))
ax.scatter(winter_samples['datetime'], winter_samples['SSC_mg/L'],
           color='black', s=15, label='SSC')
ax.set_yscale('log')
ax.set_ylabel('SSC mg/L')

# restrict temperature to the winter sampling window so the x-axis isn't stretched
t0 = winter_samples['datetime'].min().tz_localize(None) if winter_samples['datetime'].min().tzinfo is None else winter_samples['datetime'].min().tz_convert(None)
t1 = winter_samples['datetime'].max().tz_convert(None)
w = swe[(swe['Date'] >= t0) & (swe['Date'] <= t1)]

ax2 = ax.twinx()
ax2.plot(w['Date'], w['Air Temperature Maximum (degF)'], color='red', lw=1, label='Tmax')
ax2.plot(w['Date'], w['Air Temperature Minimum (degF)'], color='blue', lw=1, label='Tmin')
ax2.plot(w['Date'], w['Air Temperature Average (degF)'], color='gray', lw=1, label='Tavg')
ax2.axhline(32, color='k', ls=':', lw=0.8)   # freezing line
ax2.set_ylabel('Air temperature (°F)')
######################################################################################################
tmax = 'Air Temperature Maximum (degF)'
tmin = 'Air Temperature Minimum (degF)'
s = swe.set_index('Date').sort_index()

feat = pd.DataFrame(index=s.index)
feat['tmax_max_3d'] = s[tmax].rolling(3).max()
feat['tmax_max_7d'] = s[tmax].rolling(7).max()
feat['pdd_7d'] = (s[tmax] - 32).clip(lower=0).rolling(7).sum()   # degree-days above 32F
feat['ft_days_7d'] = ((s[tmin] < 32) & (s[tmax] > 32)).astype(int).rolling(7).sum()
feat = feat.shift(1)   # prior days only

w = winter_samples.copy()
w['date'] = w['datetime'].dt.tz_convert('America/Boise').dt.tz_localize(None).dt.normalize()
w['logssc'] = np.log10(w['SSC_mg/L'])
w['anom'] = w['logssc'] - w.groupby('site')['logssc'].transform('mean')
zeros = w['SSC_mg/L'] <= 0
print(w.loc[zeros, ['site', 'datetime', 'SSC_mg/L']])   # keep a record of which ones
w.loc[zeros, 'SSC_mg/L'] = 0.025


bydate = (w.groupby('date')
            .agg(n=('anom', 'size'), med_anom=('anom', 'median'), top=('SSC_mg/L', 'max'))
            .join(feat, how='left'))
print(bydate.round(2))
print(bydate.drop(columns=['n', 'top']).corr(method='spearman')['med_anom'].round(2))
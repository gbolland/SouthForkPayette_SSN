from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np 

input_dir = Path("SFP precip data")
files = sorted(input_dir.glob("*.csv"))

df1 = pd.read_csv('SFP precip data/cleaned/GAVI1.2026-09-13_hourly.csv')
df2 = pd.read_csv('SFP precip data/cleaned/TR255.2026-09-13_hourly.csv')
df3 = pd.read_csv('SFP precip data/cleaned/BNRI1.2026-09-16_hourly.csv')
df4 = pd.read_csv('SFP precip data/cleaned/LLGI1.2026-09-16_hourly.csv')

df1['Date_Time'] = pd.to_datetime(df1['Date_Time'])
df2['Date_Time'] = pd.to_datetime(df2['Date_Time'])
df3['Date_Time'] = pd.to_datetime(df3['Date_Time'])
df4['Date_Time'] = pd.to_datetime(df4['Date_Time'])

fig, ax = plt.subplots()
ax.plot(df1['Date_Time'], df1['precip_mm'], label = 'Ranger Station') 
ax.plot(df2['Date_Time'], df2['precip_mm'], label = 'TR255') 
ax.plot(df3['Date_Time'], df3['precip_mm'], label = 'Banner') 
ax.plot(df4['Date_Time'], df4['precip_mm'], label = 'warm springs airstrip') 

df1['rain'] = np.where(df1['precip_mm'].isna(), -1, np.where(df1['precip_mm'] > 0, 1, 0))
df2['rain'] = np.where(df2['precip_mm'].isna(), -1, np.where(df2['precip_mm'] > 0, 1, 0))
df3['rain'] = np.where(df3['precip_mm'].isna(), -1, np.where(df3['precip_mm'] > 0, 1, 0))
df4['rain'] = np.where(df4['precip_mm'].isna(), -1, np.where(df4['precip_mm'] > 0, 1, 0))

fig2, ax1 = plt.subplots()
ax1.plot(df1['Date_Time'], df1['rain'], label = 'Ranger Station') 
ax1.plot(df2['Date_Time'], df2['rain'], label = 'TR255') 
ax1.plot(df3['Date_Time'], df3['rain'], label = 'Banner') 
ax1.plot(df4['Date_Time'], df4['rain'], label = 'warm springs airstrip') 

plt.legend()
ax.legend()
plt.show()



from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np 
from scipy.stats import linregress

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

df1 = df1.rename(columns={"precip_mm": "precip_df1"})
df2 = df2.rename(columns={"precip_mm": "precip_df2"})
df3 = df3.rename(columns={"precip_mm": "precip_df3"})
df4 = df4.rename(columns={"precip_mm": "precip_df4"})

df = (
    df1[['Date_Time', 'precip_df1']]
    .merge(df2[['Date_Time', 'precip_df2']], on='Date_Time', how='outer')
    .merge(df3[['Date_Time', 'precip_df3']], on='Date_Time', how='outer')
    .merge(df4[['Date_Time', 'precip_df4']], on='Date_Time', how='outer')
    .sort_values('Date_Time')
)

df = df.sort_values("Date_Time")

fig3, ax2 = plt.subplots()
ax2.scatter(df['precip_df2'], df['precip_df4'])
plt.title('lowman x airstrip')

fig4, ax3 = plt.subplots()
ax3.scatter(df['precip_df1'], df['precip_df2'])
plt.title('ranger x lowman')

fig5, ax4 = plt.subplots()
ax4.scatter(df['precip_df1'], df['precip_df4'])
plt.title('ranger x airstrip')

df['avg_1'] = df['precip_df1'].rolling(12).sum()
df['avg_2'] = df['precip_df2'].rolling(12).sum()
df['avg_3'] = df['precip_df3'].rolling(12).sum()
df['avg_4'] = df['precip_df4'].rolling(12).sum()

fig, ax = plt.subplots()
ax.scatter(df['avg_1'], df['avg_2'], label = 'ranger x lowman')
ax.scatter(df['avg_1'], df['avg_4'], label = 'ranger x airstrip')
ax.scatter(df['avg_2'], df['avg_4'], label = 'lowman x airstrip')

df['ranger_interp'] = df['precip_df1'].interpolate() 

# calculate r at different time sums 
time_scales = [1, 3, 12, 24, 48]
for hours in time_scales:
    p1 = df['ranger_interp'].rolling(hours).sum()
    p2 = df['precip_df2'].rolling(hours).sum()
    p3 = df['precip_df3'].rolling(hours).sum()
    p4 = df['precip_df4'].rolling(hours).sum()
    
    # ranger vs lowman
    temp = pd.DataFrame({'x': p1, 'y': p2}).dropna()
    r2_12 = linregress(temp['x'], temp['y']).rvalue 

    # ranger vs airstrip
    temp = pd.DataFrame({'x': p1, 'y': p4}).dropna()
    r2_14 = linregress(temp['x'], temp['y']).rvalue 

    # lowman vs airstrip
    temp = pd.DataFrame({'x': p2, 'y': p4}).dropna()
    r2_24 = linregress(temp['x'], temp['y']).rvalue 

    print(
        f"{hours:>2} hr: "
        f"Ranger-Lowman = {r2_12:.3f}, "
        f"Ranger-Airstrip = {r2_14:.3f}, "
        f"Lowman-Airstrip = {r2_24:.3f}"
    )


plt.legend()
ax.legend()
plt.show()



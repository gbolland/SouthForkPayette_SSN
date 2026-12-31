import pandas as pd 
import matplotlib.pyplot as plt

df = pd.read_csv('03_banner_precip/bannerSummitSWE.csv')
df['Date'] = pd.to_datetime(df['Date'])

fig, ax = plt.subplots()
ax.plot(df['Date'], df['Snow Water Equivalent (in) Start of Day Values'])
ax.set_ylabel('SWE (in)')
ax.set_title('Banner Summit SWE')
plt.show()
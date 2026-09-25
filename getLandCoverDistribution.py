import pathlib
import geopandas as gpd
import numpy as np
import pandas as pd
import rioxarray
from rioxarray.exceptions import NoDataInBounds, OneDimensionalRaster
import matplotlib.pyplot as plt 
import matplotlib.cm as cm
import math

watershedFiles = ['blueJay.geojson', 'campCreek.geojson', 'canyonCreek.geojson', 'foxCreek.geojson',
                  'SFPatAlder.geojson', 'SFPaboveCanyon.geojson', 'SFPatBlueJay.geojson',
                  'SFPatChapman.geojson', 'SFPatDeadwood.geojson', 'SFPatWolf.geojson', 'summerHome.geojson',
                  'warmSpring.geojson', 'GO_Cr.geojson', 'Avalanche.geojson', 'Bear.geojson', 'SFPwapiti.geojson',
                  'HP.geojson']

NLCD_NAMES = {
    11: 'Open Water', 12: 'Perennial Ice/Snow',
    21: 'Developed, Open Space', 22: 'Developed, Low', 23: 'Developed, Medium', 24: 'Developed, High',
    31: 'Barren Land', 41: 'Deciduous Forest', 42: 'Evergreen Forest', 43: 'Mixed Forest',
    52: 'Shrub/Scrub', 71: 'Grassland/Herbaceous', 81: 'Pasture/Hay', 82: 'Cultivated Crops',
    90: 'Woody Wetlands', 95: 'Emergent Herb. Wetlands', 250: 'No Data'
}

nlcd = rioxarray.open_rasterio('Land Cover/2023_NLCD.tiff')
raster_crs = nlcd.rio.crs
res_x, res_y = nlcd.rio.resolution()
pixel_area_ha = abs(res_x * res_y) / 10_000  #  projected CRS in metres

results = {}
for f in watershedFiles:
    name = pathlib.Path(f).stem
    ws = gpd.read_file(f).to_crs(raster_crs)

    clipped = nlcd.rio.clip(ws.geometry, crs=raster_crs, all_touched=False)
    vals, counts = np.unique(clipped.values, return_counts=True)

    # Exclude the raster's nodata value from the land-cover total
    nodata_val = clipped.rio.nodata  # should be 250 for NLCD
    mask = vals != nodata_val
    vals_valid, counts_valid = vals[mask], counts[mask]
    total = counts_valid.sum()  # only actual watershed pixels

    row = {NLCD_NAMES.get(int(v), f'Class {int(v)}'): c / total * 100 for v, c in zip(vals_valid, counts_valid)}
    row['Watershed_ha'] = total * pixel_area_ha
    results[name] = row

df = pd.DataFrame.from_dict(results, orient='index')
df = df.fillna(0) 
df['area_km'] = df['Watershed_ha']/100
df = df.drop(columns='Watershed_ha')

#########################################################################################################
landcover_cols = df.columns.drop('area_km')

# consistent color for each class across every subplot
cmap = cm.get_cmap('tab20', len(landcover_cols))
color_map = {col: cmap(i) for i, col in enumerate(landcover_cols)}

fig, ax = plt.subplots(5,4)
ax=ax.flatten()

for i in range(len(df)):
    selected_row = df.iloc[i]
    chart_values = selected_row[landcover_cols]
    nonzero = chart_values[chart_values > 0]
    colors = [color_map[c] for c in nonzero.index]

    ax[i].pie(nonzero, colors=colors) # startangle=90,
    ax[i].set_title(df.index[i])

# one shared legend for every class that appears anywhere in the data
handles = [plt.Rectangle((0, 0), 1, 1, color=color_map[c]) for c in landcover_cols]
fig.legend(handles, landcover_cols, title="Overall Land Cover", loc='upper left')

#########################################################################################################
#high severity 
highSev = gpd.read_file('Burn Severity/dNBR_highSevClip.geojson').to_crs(raster_crs)

results_burn = {}
for f in watershedFiles:
    name = pathlib.Path(f).stem
    ws = gpd.read_file(f).to_crs(raster_crs)

    clipped = nlcd.rio.clip(ws.geometry, crs=raster_crs, all_touched=False)

    try: 
        clipped_burn = clipped.rio.clip(highSev.geometry, crs=raster_crs, all_touched=False)
    except NoDataInBounds: # in case watershed has no high sev burn 
        print(f"No high-severity overlap for {name}")
        results_burn[name] = {}
        continue

    vals_burn, counts_burn = np.unique(clipped_burn.values, return_counts=True)

    nodata_val_burn = clipped_burn.rio.nodata  
    mask_burn = vals_burn != nodata_val_burn
    vals_valid_burn, counts_valid_burn = vals_burn[mask_burn], counts_burn[mask_burn]
    total = counts_valid_burn.sum()  # only actual watershed pixels

    row_burn = {NLCD_NAMES.get(int(v), f'Class {int(v)}'): c / total * 100 for v, c in zip(vals_valid_burn, counts_valid_burn)}
    results_burn[name] = row_burn
df_burn = pd.DataFrame.from_dict(results_burn, orient='index')
df_burn = df_burn.fillna(0) 
df_burn = df_burn.reindex(columns=landcover_cols, fill_value=0)

df_burn.to_csv('Land Cover/highSevLandCover.csv')

#plot
cmap = cm.get_cmap('tab20', len(landcover_cols))
color_map = {col: cmap(i) for i, col in enumerate(landcover_cols)}

fig2, ax = plt.subplots(5,4)
ax=ax.flatten()

for i in range(len(df_burn)):
    selected_row = df_burn.iloc[i]
    chart_values = selected_row[landcover_cols]
    nonzero = chart_values[chart_values > 0]
    colors = [color_map[c] for c in nonzero.index]

    ax[i].pie(nonzero, colors=colors) # startangle=90,
    ax[i].set_title(df_burn.index[i])

# one shared legend for every class that appears anywhere in the data
handles = [plt.Rectangle((0, 0), 1, 1, color=color_map[c]) for c in landcover_cols]
fig2.legend(handles, landcover_cols, title="High sev burn land cover", loc='upper left')

###################################################################################################################
# medium + high sev land cover stats: 
medSev = gpd.read_file('Burn Severity/dNBR_medHighSevClip.geojson').to_crs(raster_crs)
results_burn = {}

for f in watershedFiles:
    name = pathlib.Path(f).stem
    ws = gpd.read_file(f).to_crs(raster_crs)

    clipped = nlcd.rio.clip(ws.geometry, crs=raster_crs, all_touched=False)

    try: 
        clipped_burn = clipped.rio.clip(medSev.geometry, crs=raster_crs, all_touched=False)
    except NoDataInBounds: # in case watershed has no high sev burn 
        print(f"No high-severity overlap for {name}")
        results_burn[name] = {}
        continue

    vals_burn, counts_burn = np.unique(clipped_burn.values, return_counts=True)

    nodata_val_burn = clipped_burn.rio.nodata  
    mask_burn = vals_burn != nodata_val_burn
    vals_valid_burn, counts_valid_burn = vals_burn[mask_burn], counts_burn[mask_burn]
    total = counts_valid_burn.sum()  # only actual watershed pixels

    row_burn = {NLCD_NAMES.get(int(v), f'Class {int(v)}'): c / total * 100 for v, c in zip(vals_valid_burn, counts_valid_burn)}
    results_burn[name] = row_burn
df_burn = pd.DataFrame.from_dict(results_burn, orient='index')
df_burn = df_burn.fillna(0) 
df_burn = df_burn.reindex(columns=landcover_cols, fill_value=0)

df_burn.to_csv('Land Cover/medSevLandCover.csv')

#plot
cmap = cm.get_cmap('tab20', len(landcover_cols))
color_map = {col: cmap(i) for i, col in enumerate(landcover_cols)}

fig2, ax = plt.subplots(5,4)
ax=ax.flatten()

for i in range(len(df_burn)):
    selected_row = df_burn.iloc[i]
    chart_values = selected_row[landcover_cols]
    nonzero = chart_values[chart_values > 0]
    colors = [color_map[c] for c in nonzero.index]

    ax[i].pie(nonzero, colors=colors) # startangle=90,
    ax[i].set_title(df_burn.index[i])

# one shared legend for every class that appears anywhere in the data
handles = [plt.Rectangle((0, 0), 1, 1, color=color_map[c]) for c in landcover_cols]
fig2.legend(handles, landcover_cols, title="Med sev burn land cover", loc='upper left')
plt.show()

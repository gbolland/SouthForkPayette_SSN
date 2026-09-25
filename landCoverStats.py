import pathlib

import geopandas as gpd
import numpy as np
import pandas as pd
import rioxarray
from rioxarray.exceptions import NoDataInBounds, OneDimensionalRaster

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
    90: 'Woody Wetlands', 95: 'Emergent Herb. Wetlands',
}

nlcd = rioxarray.open_rasterio('2023_NLCD.tiff', masked=True).squeeze()
raster_crs = nlcd.rio.crs
res_x, res_y = nlcd.rio.resolution()
pixel_area_ha = abs(res_x * res_y) / 10_000  # assumes projected CRS in metres

results = {}
for f in watershedFiles:
    name = pathlib.Path(f).stem
    ws = gpd.read_file(f).to_crs(raster_crs)

    try:
        clipped = nlcd.rio.clip(ws.geometry.make_valid(), crs=raster_crs, all_touched=False)
    except (NoDataInBounds, OneDimensionalRaster):
        results[name] = {'Watershed_ha': 0.0}
        continue

    vals, counts = np.unique(clipped.values, return_counts=True)
    keep = ~np.isnan(vals)
    vals, counts = vals[keep], counts[keep]
    total = counts.sum()

    row = {NLCD_NAMES.get(int(v), f'Class {int(v)}'): c / total * 100 for v, c in zip(vals, counts)}
    row['Watershed_ha'] = total * pixel_area_ha
    results[name] = row

df = pd.DataFrame.from_dict(results, orient='index').fillna(0.0)

# order columns by NLCD code, area column first; drop classes absent everywhere
lc_cols = [n for n in NLCD_NAMES.values() if n in df.columns]
lc_cols += [c for c in df.columns if c not in lc_cols and c != 'Watershed_ha']
df = df[['Watershed_ha'] + lc_cols]
df = df.loc[:, (df != 0).any(axis=0)]
df.index.name = 'Watershed'

pd.set_option('display.width', 250, 'display.max_columns', None)
df.to_csv('watershed_landcover_pct.csv')

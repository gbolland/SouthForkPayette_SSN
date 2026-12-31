import numpy as np
import pandas as pd
import geopandas as gpd
import rioxarray
from pathlib import Path
from rioxarray.exceptions import NoDataInBounds, OneDimensionalRaster
from shapely.ops import unary_union

watershedDir = Path('02_watershed_geojsons')
watershedFiles = [
    'blueJay.geojson', 'campCreek.geojson', 'canyonCreek.geojson', 'foxCreek.geojson',
    'SFPatAlder.geojson', 'SFPaboveCanyon.geojson', 'SFPatBlueJay.geojson',
    'SFPatChapman.geojson', 'SFPatDeadwood.geojson', 'SFPatWolf.geojson', 'summerHome.geojson',
    'warmSpring.geojson', 'GO_Cr.geojson', 'Avalanche.geojson', 'Bear.geojson', 'SFPwapiti.geojson',
    'HP.geojson',
]

burnSev = rioxarray.open_rasterio('05_burn_severity/wapiti_id4415011520520240725_20240924_preliminary/id4415011520520240725_20230915_20240924_dnbr.tif', masked=True)
soilBurnSev = rioxarray.open_rasterio('05_burn_severity/wapiti_id4415011520520240725_sbs/wapiti_id4415011520520240725_sbs.tif', masked=True)

print('nodata value:', soilBurnSev.rio.nodata)
print('dtype:', soilBurnSev.dtype)

vals, counts = np.unique(soilBurnSev.values, return_counts=True)
for v, c in zip(vals, counts):
    print(v, c)

# based on key and benson values - not adjusted for the fire 
DNBR_BURNED = 100    # >= low severity
DNBR_MOD    = 270    # >= moderate
DNBR_HIGH   = 660    # >= high

# SBS classes: 1 = unburned/very low, 2 = low, 3 = moderate, 4 = high
SBS_VALID = [1, 2, 3, 4]

# Equal-area CRS (NAD83 / CONUS Albers) used for the total watershed area
AREA_CRS = 'EPSG:5070'

def watershed_area_m2(gdf):
    """Total watershed area in m2, computed in an equal-area CRS."""
    return unary_union(gdf.to_crs(AREA_CRS).geometry).area


def clip_values(da, gdf):
    """Clip raster to the watershed (reprojected to the raster CRS); return 1D array of values, or None."""
    geom = unary_union(gdf.to_crs(da.rio.crs).geometry)
    try:
        # all_touched=False (pixel centers) so clipped area approximates the polygon area
        clipped = da.rio.clip([geom], crs=da.rio.crs, all_touched=False, drop=True)
    except (NoDataInBounds, OneDimensionalRaster):
        return None
    return clipped.squeeze().values.ravel()


def summarize(da, gdf, kind, prefix, total_area):
    pixel_area = abs(da.rio.resolution()[0] * da.rio.resolution()[1])   # m2
    vals = clip_values(da, gdf)

    empty = {f'{prefix}_pct_burned': 0.0, f'{prefix}_pct_high': 0.0,
         f'{prefix}_pct_mod_high': 0.0, f'{prefix}_pct_covered': 0.0}
    if vals is None:
        return empty

    if kind == 'dnbr':
        valid = np.isfinite(vals)
        v = vals[valid]
        burned, mod_high, high = v >= DNBR_BURNED, v >= DNBR_MOD, v >= DNBR_HIGH
    else:
        valid = np.isin(vals, SBS_VALID)
        v = vals[valid]
        burned, mod_high, high = v >= 2, v >= 3, v >= 4

    if v.size == 0:
        return empty

    # area of each class = pixel count * pixel area; denominator = TOTAL watershed area
    return {
        f'{prefix}_pct_burned':   100 * burned.sum() * pixel_area / total_area,
        f'{prefix}_pct_high':     100 * high.sum() * pixel_area / total_area,
        f'{prefix}_pct_mod_high': 100 * mod_high.sum() * pixel_area / total_area,
        f'{prefix}_pct_covered':  100 * v.size * pixel_area / total_area,   # % of watershed with raster data
    }


rows = []
for fname in watershedFiles:
    gdf = gpd.read_file(watershedDir / fname)
    total_area = watershed_area_m2(gdf)
    row = {'watershed': fname.replace('.geojson', ''),
           'area_km2': total_area / 1e6}
    row.update(summarize(burnSev, gdf, 'dnbr', 'dnbr', total_area))
    row.update(summarize(soilBurnSev, gdf, 'sbs', 'sbs', total_area))
    rows.append(row)

out = pd.DataFrame(rows)
out.to_csv('05_burn_severity/burn_dataset.csv', index=False)
print(out.round(1).to_string(index=False))
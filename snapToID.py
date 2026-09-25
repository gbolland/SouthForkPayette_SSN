import geopandas as gpd
from shapely.geometry import Point
import matplotlib.pyplot as plt
from pynhd import NLDI, NHD
import pandas as pd
from shapely.ops import nearest_points

lon, lat = -115.946224, 44.070872  # alder
table = pd.read_csv('SSN_siteData.csv')
nldi = NLDI()

# find hr streams within the bbox
hr = NHD("flowline_hr")
bbox = (-116.1, 43.92, -114.95, 44.56)
nhdp_hr = hr.bygeom(bbox)

# load watershed shapefile
watershed = gpd.read_file("SFPatAlder.geojson")

# clip the og network
aldershed = gpd.clip(nhdp_hr, watershed) # both are EPSG:4326

sites_gdf = gpd.GeoDataFrame(
    table,
    geometry=gpd.points_from_xy(table.Lon, table.Lat),
    crs="EPSG:4326"
)
# make sure aldershed and sites_gdf share a CRS in meters
aldershed_proj = aldershed.to_crs("ESRI:102039")
sites_proj = sites_gdf.to_crs("ESRI:102039")

def nearest_segment(point, network):
    dists = network.geometry.distance(point)
    nearest_idx = dists.idxmin()
    return network.loc[nearest_idx, 'permanent_identifier'], dists.min()

results = []
for idx, row in sites_proj.iterrows():
    pid, dist = nearest_segment(row.geometry, aldershed_proj)
    results.append({"row_index": idx, "permanent_identifier": pid, "snap_dist_m": dist})

snap_df = pd.DataFrame(results).set_index("row_index")
table = table.drop(columns=['permanent_identifier', 'snap_dist_m'])
table = table.join(snap_df)
print(table['permanent_identifier'])

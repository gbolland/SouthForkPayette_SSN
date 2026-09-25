import geopandas as gpd
import shapely.geometry as sgeom
from shapely.geometry import Point
import matplotlib.pyplot as plt
from pynhd import NLDI, NHD
import pandas as pd

lon, lat = -115.946224, 44.070872  # alder outflow
table = pd.read_csv('SSN_siteData.csv')
nldi = NLDI()

# find hr streams within the bbox
hr = NHD("flowline_hr")
bbox = (-116.1, 43.92, -114.95, 44.56)
nhdp_hr = hr.bygeom(bbox)

# load watershed shapefile
watershed = gpd.read_file("SFPatAlder.geojson")

# clip the og network
aldershed = gpd.clip(nhdp_hr, watershed) 

#project to meter based crs 
aldershed_proj = aldershed.to_crs(epsg=26911)  # NAD83 / UTM Zone 11N

# save geopackage
aldershed_proj.to_file("aldershed_network.gpkg", layer="streams", driver="GPKG")


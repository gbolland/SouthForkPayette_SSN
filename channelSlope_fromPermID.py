import geopandas as gpd
from shapely.geometry import Point
import matplotlib.pyplot as plt
from pynhd import NLDI, NHD
import pandas as pd
import requests
import zipfile, io
import geopandas as gpd
import fiona
import os
import pyogrio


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

gdb_path = "nhdplus_epasnapshot2022_id.gdb" # vaa download path 
flow_full = gpd.read_file(gdb_path, layer="nhdflowline_id") # read vaa file
vaa = gpd.read_file(gdb_path, layer="nhdplusflowlinevaa_id") # sectiom of vaa w slope
id_bridge = flow_full[['permanent_identifier', 'nhdplusid']] #links perm id with nhd plus id
vaa_slope = vaa[['nhdplusid', 'slope']] # finds slope based on nhd plus id
lookup = id_bridge.merge(vaa_slope, on='nhdplusid', how='left') # merge on nhd plus id
table['permanent_identifier'] = table['permanent_identifier'].astype(str) # convert both to str 
lookup['permanent_identifier'] = lookup['permanent_identifier'].astype(str)
table = table.merge(lookup, on='permanent_identifier', how='left') # link slope back to perm id 
table.loc[table['slope'] == -9998, 'slope'] = None # sets placeholder values to NaN
print(table[['permanent_identifier', 'slope']]) # prints just perm id and slope
# slope is unitless (meters rise/meters run)
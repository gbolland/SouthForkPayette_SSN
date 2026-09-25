import geopandas as gpd
import shapely.geometry as sgeom
from shapely.geometry import Point
import matplotlib.pyplot as plt
from pynhd import NLDI, NHD
import pandas as pd
import rasterio
from rasterio.plot import show
from rasterio.mask import mask
import networkx as nx

lon, lat = -115.946224, 44.070872  # alder outflow
table = pd.read_csv('SSN_siteData.csv')
nldi = NLDI()
#load dNBR raster, values range from -32768 to 1208, scale is -2000 to 2000
bs = rasterio.open('dNBR.tif')

samplingSites = [
    ((44.134299, -115.323100), ["BJC"]),
    ((44.144472, -115.30525), ["WSC"]),
    ((44.1725732, -115.2435716), ["CNYC"]),
    ((44.1723381,-115.221068), ["CPC"]),
    ((44.070872, -115.946224), ["SFP@AC"]),
    ((44.081112, -115.657923), ["SFP@DWR"]),
    ((44.135740, -115.323825), ["SFP@BJC"]),
    ((44.155124, -115.289368), ["SFP@CHC"]),
    ((44.164747, -115.273945), ["SFP@WC"]),
    ((44.165344, -115.270915), ["FC"]),
    ((44.172027, -115.243745), ["SFP@CNYC"]),
    ((44.172224, -115.221068), ["SHC"]),
    ((44.166913,-115.221896), ["SFP@SHC"]),
    ((44.16374,-115.19223), ["BC"]),
    ((44.19125,-115.2487), ["GO"]),
    ((44.20647,-115.24697), ["AC"]),
    ((44.24826,-115.2147), ["HP"])
]

# find hr streams within the bbox
hr = NHD("flowline_hr")
bbox = (-116.1, 43.92, -114.95, 44.56)
nhdp_hr = hr.bygeom(bbox)

# load watershed shapefile
watershed = gpd.read_file("SFPatAlder.geojson")

# clip the og network
aldershed = gpd.clip(nhdp_hr, watershed) 
aldershed = aldershed.to_crs(bs.crs)

bs = rasterio.open('dNBR.tif')
fig, ax = plt.subplots()
aldershed.plot(ax=ax, label = 'stream network', color = 'lightblue', zorder = 1)
show(bs, ax=ax, cmap='terrain', zorder = 0)

#plot points 
(gpd.GeoDataFrame(geometry=[sgeom.Point(lon, lat)] # alder 
                  ,crs='EPSG:4326').to_crs(bs.crs).plot
                  (ax=ax, color="red", label="alder outflow", zorder = 2))
#ranger station in garden valley # gavi 15 min data, meh  
(gpd.GeoDataFrame(geometry=[sgeom.Point(-115.92154380388081, 44.06276942535811)]
                  ,crs='EPSG:4326').to_crs(bs.crs).plot
                  (ax=ax, color="green", label="ranger station",zorder = 2))
# banner summit: 44.3031, -115.2331 # wheres the rest of it??, 1 hour not accumulated 
(gpd.GeoDataFrame(geometry=[sgeom.Point(-115.2331, 44.3031)]
                  ,crs='EPSG:4326').to_crs(bs.crs).plot
                  (ax=ax, color="orange", label="banner summit", zorder = 2))
# TR255 RAWS: 44.08461, -115.58478 # boise portable two seems good data, full span 
(gpd.GeoDataFrame(geometry=[sgeom.Point(-115.58478, 44.08461)]
                  ,crs='EPSG:4326').to_crs(bs.crs).plot
                  (ax=ax, color="green", label="TR255 RAWS", zorder = 2))
# warm springs airstrip: 44.14222, -115.31406 # good accumulated 15 min data starts at 222mm
(gpd.GeoDataFrame(geometry=[sgeom.Point(-115.31406, 44.14222)]
                  ,crs='EPSG:4326').to_crs(bs.crs).plot
                  (ax=ax, color="orange", label="warm springs airstrip", zorder = 2))
# wapiti burn site station - shit data 

for coords, name in samplingSites:
    lat, lon = coords
    site_name = name[0]
    point = gpd.GeoDataFrame(geometry=[sgeom.Point(lon, lat)], crs="EPSG:4326" ).to_crs(bs.crs)
    point.plot(ax=ax, color="blue", label=site_name, zorder=2)

plt.show()
bs.close()

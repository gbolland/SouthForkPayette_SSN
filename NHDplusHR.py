import geopandas as gpd
import shapely.geometry as sgeom
import matplotlib.pyplot as plt
from pynhd import NLDI, NHD

lon, lat = -115.946224, 44.070872 # alder 

#find hr streams within the bbox 
hr = NHD("flowline_hr")
bbox = (-116.1,43.92,-114.95,44.56)
nhdp_hr = hr.bygeom(bbox)

#load watershed shapfile
watershed = gpd.read_file('SFPatAlder.geojson')

#clip the og network 
aldershed = gpd.clip(nhdp_hr, watershed.geometry)

aldershed_proj = aldershed.to_crs(epsg=32611)  # UTM zone 11N - covers Idaho
aldershed_proj.to_file("aldershed_streams.gpkg", driver="GPKG", layer="streams")

#plot
fig, ax = plt.subplots()
aldershed.plot(ax=ax, label = 'stream network', color = 'blue')
gpd.GeoDataFrame(geometry=[sgeom.Point(lon, lat)], crs=4326).plot(
    ax=ax, color="red", label="alder outflow"
)
ax.legend()
plt.show()


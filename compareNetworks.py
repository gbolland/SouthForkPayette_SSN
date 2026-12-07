import geopandas as gpd
import shapely.geometry as sgeom
from shapely.geometry import Point
import matplotlib.pyplot as plt
from pynhd import NLDI, NHD
import pandas as pd

samplingSites = [
    ((44.134299, -115.323100), ["BJC"]),
    ((44.144472, -115.30525), ["WSC"]),
    ((44.1725732, -115.2435716), ["CNYC"]),
    ((44.17323, -115.22195), ["CPC"]),
    ((44.070872, -115.946224), ["SFP@AC"]),
    ((44.081112, -115.657923), ["SFP@DWR"]),
    ((44.135740, -115.323825), ["SFP@BJC"]),
    ((44.155124, -115.289368), ["SFP@CHC"]),
    ((44.164747, -115.273945), ["SFP@WC"]),
    ((44.165344, -115.270915), ["FC"]),
    ((44.172027, -115.243745), ["SFP@CNYC"]),
    ((44.17224, -115.221068), ["SHC"]),
    ((44.166913,-115.221896), ["SFP@SHC"]),
    ((44.16374,-115.19223), ["BC"]),
    ((44.19125,-115.2487), ["GO"]),
    ((44.20647,-115.24697), ["AC"]),
    ((44.24826,-115.2147), ["HP"])
]

# Read watersheds
existing = gpd.read_file("12_archives/anna_SFP/alder/SFP_full_channet.shp")
nhd = gpd.read_file("01_nhd_data/STREAM.gpkg", layer="aldershed_corrected")

existing = existing.set_crs('EPSG:4326')
existing = existing.to_crs('EPSG:26911')

# Combine all stream lines 
existing_lines = existing.geometry.union_all()
nhd_lines = nhd.geometry.union_all()

# make and create buffer 
existing_buffer = existing_lines.buffer(20)
nhd_buffer = nhd_lines.buffer(20)
# keep existing where its within 20 m
overlap = existing_lines.intersection(nhd_buffer)
nhd_overlap = nhd_lines.intersection(existing_buffer)

#find lengths
existing_length = existing_lines.length
existing_overlap_length = overlap.length
nhd_length = nhd_lines.length
nhd_overlap_length = nhd_overlap.length

print(f'% of existing covered by nhd: {existing_overlap_length/existing_length}')
print(f'extra in nhd: {(nhd_length-nhd_overlap_length)/nhd_length}')

# plot
fig, ax = plt.subplots()

existing.plot(ax=ax, color = 'blue',linewidth = 2)
nhd.plot(ax=ax, color="green", linewidth=0.5)
gpd.GeoSeries([overlap.buffer(20)], crs="EPSG:26911").plot(ax=ax, color="purple", alpha=0.5)

for coordinate, name in samplingSites:
    lat, lon = coordinate 
    siteName = name[0]
    point = gpd.GeoDataFrame(geometry=[sgeom.Point(lon, lat)], crs="EPSG:4326" ).to_crs('EPSG:26911')
    point.plot(ax=ax, color="red", label=siteName, zorder=2)

ax.legend()
plt.show()
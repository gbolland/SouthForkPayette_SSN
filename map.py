import geopandas as gpd
import folium

# stream network -> lat/lon
edges = gpd.read_file("11_SSN_final_input/edges.gpkg").to_crs(4326)

#debris flow coords with date
debris_flows = {
    "SH_DF1": (44.16677415, -115.2217327, "2024-09-16"),
    "CC_DF14": (44.2928033, -115.2250596, "2025-08-26"),
    "CC_DF12": (44.28693056, -115.2253123, "2025-08-26"),
    "CC_DF11": (44.28283802, -115.2243154, "2025-08-26"),
    "NFCC_DF2": (44.26037027, -115.1985172, "2025-08-26"),
    "CC_DF13": (44.28997745, -115.2255604, "2025-08-26"),
    "SFP_Chap_DF1": (44.15430416, -115.2911698, "2025-07-04"),
    "SFP_Chap_DF1_2": (44.15430416, -115.2911698, "2025-10-03"),
    "NFCC_DF1": (44.26016, -115.19881, "2025-08-26"),
    "CC_DF4": (44.27479, -115.22042, "2025-08-26"),
    "CC_DF4_2": (44.27479, -115.22042, "2025-10-03"),
    "CC_DF4_3": (44.27479, -115.22042, "2026-07-22"),
    "CC_DF3": (44.27249, -115.21996, "2026-07-22"),
    "CC_DF7": (44.27863, -115.22121, "2025-08-26"),
    "CC_DF7_2": (44.27863, -115.22121, "2026-07-22"),
    "CC_DF15": (44.29364281, -115.22456, "2025-08-26"),
    "CC_DF8": (44.27949, -115.22215, "2025-08-26"),
    "CC_DF8_2": (44.27949, -115.22215, "2025-10-03"),
    "CC_DF8_3": (44.27949, -115.22215, "2026-07-22"),
    "CC_DF1": (44.26655, -115.21984, "2026-07-22"),
    "CC_DF9": (44.27919, -115.22407, "2026-07-22"),
    "CC_DF8_deposit": (44.27913, -115.22283, "2025-08-26"),
    "CC_DF8_deposit_2": (44.27913, -115.22283, "2025-10-03"),
    "CC_DF8_deposit_3": (44.27913, -115.22283, "2026-07-22"),
    "CC_DF2_deposit": (44.27133, -115.21924, "2025-10-03"),
    "CC_DF2_deposit_2": (44.27133, -115.21924, "2026-07-22"),
    "BC_DF1": (44.16193, -115.19111, "2026-07-17"),
    "TC_DF3": (44.157, -115.13477, "2025-08-26"),
    "TC_DF3_2": (44.157, -115.13477, "2026-07-22"),
    "TC_DF5": (44.15552, -115.12667, "2026-07-22"),
    "TC_DF10": (44.15472, -115.11986, "2026-07-22"),
    "TC_DF11": (44.15715, -115.11886, "2026-07-22"),
    "TC_DF3_post0722": (44.15707, -115.13483, "2025-08-26"),
    "TC_DF3_post0722_2": (44.15707, -115.13483, "2026-07-22"),
    "TC_DF6": (44.15727, -115.12683, "2025-08-26"),
    "TC_DF6_2": (44.15727, -115.12683, "2026-07-22"),
    "TC_DF7": (44.1571, -115.12524, "2026-07-22"),
    "TC_DF14": (44.15798, -115.11327, "2026-07-22"),
    "TC_DF13": (44.15747, -115.11691, "2026-07-22"),
    "TC_DF1": (44.14931, -115.15076, "2026-07-22"),
    "TC_DF12": (44.15469, -115.11597, "2025-08-26"),
    "TC_DF12_2": (44.15469, -115.11597, "2026-07-22"),
    "TC_DF9": (44.15739, -115.12286, "2026-07-22"),
    "TC_DF15": (44.16182, -115.10611, "2026-07-22"),
    "TC_DF8": (44.15713, -115.12404, "2026-07-22"),
    "TC_DF2": (44.15339, -115.14475, "2026-07-22"),
    "TC_DF4": (44.15748, -115.12793, "2026-07-22"),
    "Camp_DF1": (44.1815492, -115.221484, "2024-09-16"),
    "SH_DF2": (44.1694881, -115.2105455, "2024-09-16"),
    "SH_DF3": (44.16894695, -115.2085415, "2024-09-16"),
    "SH_DF4": (44.16872711,	-115.2086594, "2024-09-16"),
}

#sampling location coords
sampling_sites = {
    "BJ_Cr":     (44.134299, -115.323100),
    "Warm_Sp":     (44.144472, -115.30525),
    "Canyon_Cr_SFP": (44.1725732, -115.2435716),
    "Camp_Cr":     (44.17323, -115.22195),
    "SFP_Alder_Cr":  (44.070872, -115.946224),
    "SFP_Alder_Cr_AM": (44.070872, -115.946224),
    "SFP_DW": (44.081112, -115.657923),
    "SFP_DW_AM": (44.081112, -115.657923),
    "SFP_BJ": (44.135740, -115.323825),
    "SFP_Chap": (44.155124, -115.289368),
    "SFP_Wolf_Cr":  (44.164747, -115.273945),
    "Fox_Cr":      (44.165344, -115.270915),
    "SFP_Canyon_Cr":(44.172027, -115.243745),
    "SH_Cr":     (44.17224, -115.221068),
    "SFP_Wapiti": (44.16203, -115.18861),
    "Bear_Cr": (44.16374, -115.19223),
    "GO_Cr": (44.19125, -115.2487),
    "Avalanche_Cr": (44.20647, -115.24697),
    "HP":      (44.24826, -115.2147),
    "Wapiti_Cr": (44.16444, -115.2235),
    "Canyon_Cr_DF_2": (44.2927, -115.22516),
    "Canyon_Cr_DF_4": (44.28642, -115.22524),
    "Canyon_Cr_DF_5": (44.28213, -115.22436),
    "Canyon_Cr_DF_8": (44.27167, -115.21935),
    "Canyon_Cr_slump1": (44.26965, -115.21948),
    "Chapman_Cr": (44.1542, -115.2900),
    "Nutcracker_Cr": (44.173541, -115.234747),
}

def group(points, has_date):
    """Merge entries sharing identical coordinates into one marker."""
    groups = {}
    for name, v in points.items():
        label = f"{name} ({v[2]})" if has_date else name
        groups.setdefault((v[0], v[1]), []).append(label)
    return groups

m = folium.Map(tiles=None)
m.get_root().html.add_child(folium.Element(
    "<style>.leaflet-container {background: white;}</style>"))

folium.GeoJson(edges[["geometry"]],
               style_function=lambda f: {"color": "steelblue", "weight": 2}).add_to(m)

for (lat, lon), labels in group(sampling_sites, False).items():
    folium.CircleMarker([lat, lon], radius=6, color="blue", fill=True,
                        tooltip="<br>".join(labels)).add_to(m)

for (lat, lon), labels in group(debris_flows, True).items():
    folium.CircleMarker([lat, lon], radius=6, color="red", fill=True,
                        tooltip="<br>".join(labels)).add_to(m)

m.fit_bounds(m.get_bounds())
m.save("sampling_map.html")

import matplotlib.pyplot as plt
import numpy as np

# ---- Static image: stream network + sampling sites only ----
fig, ax = plt.subplots(figsize=(8, 6), dpi=300)

edges.plot(ax=ax, color="steelblue", zorder=1)

site_lons = [v[1] for v in sampling_sites.values()]
site_lats = [v[0] for v in sampling_sites.values()]
ax.scatter(site_lons, site_lats, color="red",
        zorder=2, label = 'Sampling Sites')

# ax.legend()

# keep the map from looking stretched at this latitude
mean_lat = np.mean(site_lats)
ax.set_aspect(1 / np.cos(np.radians(mean_lat)))

ax.set_axis_off()
fig.savefig("sampling_sites_map.png", bbox_inches="tight",
            facecolor="white", transparent=False)
plt.show()
plt.close(fig)
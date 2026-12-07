import geopandas as gpd
import pandas as pd
from shapely.geometry import Point

# Only these flows use the IP-to-toe path; every other flow is a toe point.
PATH_FLOWS = ["BC_DF1", "SH_DF1", "SFP_Chap_DF1"]  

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
    "Canyon_Cr_DF_1": (44.29334, -115.22492),
    "Canyon_Cr_DF2": (44.2927, -115.22516),
    "Canyon_Cr_DF_3": (44.28901, -115.22576),
    "Canyon_Cr_DF4": (44.28642, -115.22524),
    "Canyon_Cr_DF5": (44.28213, -115.22436),
    "Canyon_Cr_DF8": (44.27167, -115.21935),
    "Canyon_Cr_slump1": (44.26965, -115.21948),
    "Canyon_Cr_Banner": (44.29403, -115.22449),
    "Chapman_Cr": (44.1542, -115.2900),
    "Nutcracker_Cr": (44.17271, -115.23296),
}

network = gpd.read_file("11_SSN_final_input/edges.gpkg").to_crs(5070)  # meters
network["geometry"] = network.geometry.force_2d()                      # drop elevation

#convert from multi linestring to linestring 
network = network.explode(index_parts=False).reset_index(drop=True)
network.index = network.index + 1                                      # segment ids start at 1

# Find each segment's downstream neighbor: the segment that starts where this one ends
starts = {}
for seg_id, line in network.geometry.items():
    x, y = line.coords[0]
    starts.setdefault((round(x, 2), round(y, 2)), []).append(seg_id)

down_ids = []
for seg_id, line in network.geometry.items():
    x, y = line.coords[-1]
    nxt = [s for s in starts.get((round(x, 2), round(y, 2)), []) if s != seg_id]
    down_ids.append(nxt[0] if nxt else 0)                              # 0 = outlet
network["DnHydroSeq"] = down_ids

# traverse downstream
def chain_offsets(seg, pos):
    """Walk downstream from a point. Returns {segment: distance from the point to that
    segment's upstream end}; for the start segment that is -pos."""
    offsets = {seg: -pos}
    dist = network.geometry.loc[seg].length - pos
    seg = network.loc[seg, "DnHydroSeq"]
    while seg != 0 and seg not in offsets:
        offsets[seg] = dist
        dist += network.geometry.loc[seg].length
        seg = network.loc[seg, "DnHydroSeq"]
    return offsets

#snap site to network 
site_snaps = {}
for name, (lat, lon) in sampling_sites.items():
    pt = gpd.GeoSeries([Point(lon, lat)], crs=4326).to_crs(5070).iloc[0]
    dists = network.geometry.distance(pt)          # distance to every segment
    seg = dists.idxmin()                           # nearest segment
    snap_dist = dists.min()                        # how far the site was moved (m)
    pos = network.geometry.loc[seg].project(pt)    # distance along that segment (m)
    site_snaps[name] = (seg, snap_dist, pos)

#read in debris flow spreadsheet 
flows = pd.read_csv(
    "06_debris_flows/updated_df/Preliminary_Wapiti_fire_inventory_debris_flow_only.csv"
).dropna(subset=["lat_toe", "lon_toe", "lat_ip", "lon_ip"])
flows["title"] = flows["title"].astype(str).str.strip()
flows["_date"] = pd.to_datetime(
    flows["date_first_event"].astype("Int64").astype(str),   # yyyymmdd
    format="%Y%m%d", errors="coerce"
)

#for each flow measure distance to site 
rows = []

# groupby("title") splits the table into one group per debris flow. A single
# flow can have several rows in the CSV (e.g. one per event date), so `g` holds
# all the rows for one flow and `title` is that flow's name.
# sort=False keeps the flows in the order they appear in the file.
for title, g in flows.groupby("title", sort=False):
    dates = sorted(g["_date"].dropna().dt.strftime("%Y-%m-%d").unique())
    if not dates:
        print(f"Skipping {title}: no usable date_first_event")
        continue
    if len(g[["lat_toe", "lon_toe", "lat_ip", "lon_ip"]].drop_duplicates()) > 1:
        print(f"WARNING {title}: multiple geometries, using the first")
    r = g.iloc[0]

    # Snap the toe to the network
    pt = gpd.GeoSeries([Point(r.lon_toe, r.lat_toe)], crs=4326).to_crs(5070).iloc[0]
    dists = network.geometry.distance(pt)
    toe_seg = dists.idxmin()
    toe_d = dists.min()
    toe_pos = network.geometry.loc[toe_seg].project(pt)

    # Path flows: measure from the IP, and path_len is the IP-to-toe distance
    path_len = None
    if title in PATH_FLOWS:
        pt = gpd.GeoSeries([Point(r.lon_ip, r.lat_ip)], crs=4326).to_crs(5070).iloc[0]
        dists = network.geometry.distance(pt)
        ip_seg = dists.idxmin()
        ip_pos = network.geometry.loc[ip_seg].project(pt)

        start = chain_offsets(ip_seg, ip_pos)
        if toe_seg in start and start[toe_seg] + toe_pos >= 0:
            path_len = start[toe_seg] + toe_pos
            print(f"{title}: path length {path_len:.0f} m")
        else:
            print(f"WARNING {title}: no downstream path from IP to toe, using toe point")

    # Toe-point flows (and path flows whose path failed) measure from the toe
    if path_len is None:
        start = chain_offsets(toe_seg, toe_pos)

    # Distance from the start point to each site
    for site, (s_seg, s_d, s_pos) in site_snaps.items():
        d = None                                   # None = site is not downstream
        if s_seg in start and start[s_seg] + s_pos >= 0:
            d = start[s_seg] + s_pos

        in_path = 0
        if path_len is not None and d is not None:
            if d <= path_len:
                d, in_path = 0.0, 1                # site is inside the flow path
            else:
                d -= path_len                      # site is below the toe

        for date in dates:
            rows.append({
                "flow": title,
                "flow_date": date,
                "site": site,
                "flowline_id": network.loc[toe_seg, "permanent_identifier"],
                "flow_to_stream_m": toe_d,
                "site_snap_m": s_d,
                "downstream_dist_m": d,
                "in_flow_path": in_path,
            })

results = pd.DataFrame(rows)
results.to_csv("06_debris_flows/site_debrisFlow_data_v2.csv", index=False)

print(f"\nSaved {len(results)} rows to 06_debris_flows/site_debrisFlow_data_v2.csv")
print("\nSites inside a flow path:")
print(results[results["in_flow_path"] == 1].groupby("flow")["site"].unique())
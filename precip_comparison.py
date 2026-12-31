import pandas as pd

# run from the SouthForkPayette_SSN folder
samples = pd.read_csv("09_intermediate_sheets/final.csv")
sites = pd.read_csv("SSN_siteData.csv")

precip_cols = ["warm_sp_48hr", "precip_prev_48h"]

# for site in sites["SiteName"].dropna().unique():
#     site_data = samples[samples["site"] == site]
#     print(f"\n{site}")

#     for col in precip_cols:
#         # keep only rows where both precip and SSC exist
#         pair = site_data[[col, "SSC_mg/L"]].dropna()

#         # need at least 3 points and some variation in both columns
#         if len(pair) < 3 or (pair.nunique() < 2).any():
#             print(f"  {col}: not enough data (n={len(pair)})")
#             continue

#         r = pair[col].corr(pair["SSC_mg/L"])
#         print(f"  {col}: r = {r:.3f} (n={len(pair)})")

########################################################################

path = "09_intermediate_sheets/final.csv"
samples = pd.read_csv(path, dtype={"datetime": str})

canyon_sites = [
    "Canyon_Cr_SFP",
    "Canyon_Cr_DF2",
    "Canyon_Cr_DF4",
    "Canyon_Cr_DF5",
    "Canyon_Cr_DF8",
    "Canyon_Cr_slump1",
    "Canyon_Cr_DF_1",
    "Canyon_Cr_DF_3",
    "Canyon_Cr_Banner",
]

is_canyon = samples["site"].isin(canyon_sites)
# warm springs by default, original gauge for Canyon Creek sites
samples["compiled_precip_48h"] = samples["warm_sp_48hr"]
samples.loc[is_canyon, "compiled_precip_48h"] = samples.loc[is_canyon, "precip_prev_48h"]

# check which sites use the original gauge
print(samples.loc[is_canyon, "site"].value_counts())
print("Missing values:", samples["compiled_precip_48h"].isna().sum())

samples.to_csv(path, index=False)

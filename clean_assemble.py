import pandas as pd
import numpy as np

SITE_MAP = {
    "BJ_Cr": "Blue Jay Creek",
    "Warm_Sp": "Warm Spring Creek",
    "Canyon_Cr_SFP": "Canyon Creek",
    "Camp_Cr": "Camp Cr",
    "SFP_Alder_Cr": "SFP at Alder Cr",
    "SFP_Alder_Cr_AM": "SFP at Alder Cr",
    "SFP_DW": "SFP at Deadwood",
    "SFP_DW_AM": "SFP at Deadwood",
    "SFP_BJ": "SFP at Blue Jay",
    "SFP_Chap": "SFP at Chapman Cr",
    "SFP_Wolf_Cr": "SFP at Wolf Creek",
    "Fox_Cr": "Fox Creek",
    "SFP_Canyon_Cr": "SFP above Canyon Cr",
    "SH_Cr": "Summer Home Creek",
    "SFP_Wapiti": "SFP at Wapiti Bridge",
    "Bear_Cr": "Bear Cr",
    "GO_Cr": "GO Cr",
    "Avalanche_Cr": "Avalanche Cr",
    "HP": "HP on Canyon",
}

#####################################################################################
def calculateSSC(df):
    #convert -9999 to NaN
    df = df.replace(-9999, np.nan)

    #suspended sediment calculations 
    df['water_mass_Kg'] = (df['bottle_full'] - df['bottle_tare']) /1000
    df['water_volume_L'] = df['water_mass_Kg']
    df['susp_sed_mass_mg'] = (df['tin_filter_sed_ashed_weight']-df['tin_filter_weight']) *1000
    df['SSC_mg/L'] = df['susp_sed_mass_mg']/df['water_volume_L']
    #clip to zero 
    df['SSC_mg/L'] = df['SSC_mg/L'].clip(lower=0)
    return df
#####################################################################################

samples = pd.read_csv('09_intermediate_sheets/sample_with_debris_flow.csv')
siteData = pd.read_csv('SSN_siteData.csv')

samples = calculateSSC(samples)

samples["SiteName"] = samples["site"].replace(SITE_MAP)

samples = samples.merge(
    siteData,
    on="SiteName",
    how="left",
    validate="many_to_one",  
    indicator=True,
)

print(samples.loc[samples["_merge"] == "left_only", "site"].unique())
samples = samples.drop(columns="_merge")

samples.to_csv('09_intermediate_sheets/all_data_unclean.csv', index = False)
samples.to_csv('09_intermediate_sheets/all_data_clean.csv', index = False)
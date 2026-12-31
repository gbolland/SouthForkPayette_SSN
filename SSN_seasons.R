library(SSN2)
library(sf)
library(tidyverse)
library(parallel)
library(ggplot2)
library(dplyr)

setwd("~/Downloads/SouthForkPayette_SSN")

sfp <- ssn_import(
  path = normalizePath("13_SSN_MODEL/Output/SSN1.ssn"),
  overwrite = TRUE
)
summary(sfp)

#####################################################################################################
obs_date <- as.Date(sfp$obs$datetime, tz = "America/Boise")

sfp$obs$season <- case_when(
  # WY2025
  obs_date >= as.Date("2024-10-31") & obs_date <  as.Date("2025-03-25") ~ "winter",
  obs_date >= as.Date("2025-03-25") & obs_date <= as.Date("2025-05-21") ~ "snowmelt",
  # WY2026
  obs_date >= as.Date("2025-10-25") & obs_date <  as.Date("2026-03-17") ~ "winter",
  obs_date >= as.Date("2026-03-17") & obs_date <= as.Date("2026-05-15") ~ "snowmelt",
  TRUE ~ "summer"
)

# check sample sizes per season (and per site) before fitting anything
table(sfp$obs$season)
table(sfp$obs$season, sfp$obs$locID)

################################################################################################

# ---- Split into three SSN objects ----
out_dir <- file.path(path.expand("~"), "SSN_seasons")
dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)

sfp_winter <- ssn_subset(sfp, path = file.path(out_dir, "winter.ssn"),   subset = season == "winter",   overwrite = TRUE)
sfp_melt   <- ssn_subset(sfp, path = file.path(out_dir, "snowmelt.ssn"), subset = season == "snowmelt", overwrite = TRUE)
sfp_summer <- ssn_subset(sfp, path = file.path(out_dir, "summer.ssn"),   subset = season == "summer",   overwrite = TRUE)

nrow(sfp_winter$obs) 
nrow(sfp_melt$obs)
nrow(sfp_summer$obs)   # 152, 102, 348

#####################################################################################################

#winter
sfp_winter$obs$SSC_mg_L_adj <- ifelse(sfp_winter$obs$SSC_mg_L == 0, 0.024, sfp_winter$obs$SSC_mg_L)
sfp_winter$obs$log_SSC <- log(sfp_winter$obs$SSC_mg_L_adj) # uses log transform of SSC
sfp_winter$obs$log_discharge <- log(sfp_winter$obs$Discharge.cfs.) # uses log of discharge
sfp_winter$obs$log_ws_area_km2 <- log(sfp_winter$obs$ws_area_km2) # uses log of watershed area
sfp_winter$obs$log_days_since_fire_end <- log1p(sfp_winter$obs$days_since_fire_end) # log plus one of days since fire end
sfp_winter$obs$flow_recency_sq <- sfp_winter$obs$flow_recency^2 # square the debris flow params
sfp_winter$obs$flow_proximity_sq <- sfp_winter$obs$flow_proximity^2 # ^
sfp_winter$obs$flow_to_stream_sq <- sfp_winter$obs$flow_to_stream^2 # ^

# snowmelt
sfp_melt$obs$SSC_mg_L_adj <- ifelse(sfp_melt$obs$SSC_mg_L == 0, 0.024, sfp_melt$obs$SSC_mg_L)
sfp_melt$obs$log_SSC <- log(sfp_melt$obs$SSC_mg_L_adj) # uses log transform of SSC
sfp_melt$obs$log_discharge <- log(sfp_melt$obs$Discharge.cfs.) # uses log of discharge
sfp_melt$obs$log_ws_area_km2 <- log(sfp_melt$obs$ws_area_km2) # uses log of watershed area
sfp_melt$obs$log_days_since_fire_end <- log1p(sfp_melt$obs$days_since_fire_end) # log plus one of days since fire end
sfp_melt$obs$flow_recency_sq <- sfp_melt$obs$flow_recency^2 # square the debris flow params
sfp_melt$obs$flow_proximity_sq <- sfp_melt$obs$flow_proximity^2 # ^
sfp_melt$obs$flow_to_stream_sq <- sfp_melt$obs$flow_to_stream^2 # ^

# summer
sfp_summer$obs$SSC_mg_L_adj <- ifelse(sfp_summer$obs$SSC_mg_L == 0, 0.024, sfp_summer$obs$SSC_mg_L)
sfp_summer$obs$log_SSC <- log(sfp_summer$obs$SSC_mg_L_adj) # uses log transform of SSC
sfp_summer$obs$log_discharge <- log(sfp_summer$obs$Discharge.cfs.) # uses log of discharge
sfp_summer$obs$log_ws_area_km2 <- log(sfp_summer$obs$ws_area_km2) # uses log of watershed area
sfp_summer$obs$log_days_since_fire_end <- log1p(sfp_summer$obs$days_since_fire_end) # log plus one of days since fire end
sfp_summer$obs$flow_recency_sq <- sfp_summer$obs$flow_recency^2 # square the debris flow params
sfp_summer$obs$flow_proximity_sq <- sfp_summer$obs$flow_proximity^2 # ^
sfp_summer$obs$flow_to_stream_sq <- sfp_summer$obs$flow_to_stream^2 # ^

#####################################################################################################

ssn_create_distmat(sfp_winter, overwrite = TRUE)
ssn_create_distmat(sfp_melt, overwrite = TRUE)
ssn_create_distmat(sfp_summer, overwrite = TRUE)

winterLM <- ssn_lm(
  formula = log_SSC ~ compiled_precip_48h + Discharge.cfs. + days_since_fire_end + flow_recency + df_prox_25km,
  sfp_winter,
  tailup_type = "exponential", taildown_type = "spherical", euclid_type = "gaussian",
  additive = "afvArea",
  random = ~as.factor(locID)
)
#days_since_fire_end
#elevation, ws_area_km2, flow_proximity,

meltLM <- ssn_lm(
  formula = log_SSC ~ compiled_precip_48h + Discharge.cfs. + flow_recency + sbs_pct_mod_high +
  days_since_fire_end + log_ws_area_km2 + LC_Evergreen_Forest + ws_slope_mean_pct + df_prox_25km,
  sfp_melt,
  tailup_type = "exponential", taildown_type = "spherical", euclid_type = "gaussian",
  additive = "afvArea",
  random = ~as.factor(locID)
)

summerLM <- ssn_lm(
  formula = log_SSC ~ compiled_precip_48h + Discharge.cfs. + flow_recency + sbs_pct_mod_high + 
  days_since_fire_end + df_prox_25km + log_ws_area_km2 + Kw_whole + ws_slope_mean_pct,
  sfp_summer,
  tailup_type = "exponential", taildown_type = "spherical", euclid_type = "gaussian",
  additive = "afvArea",
  random = ~as.factor(locID)
)

# aug <- augment(summerLM)
# write.csv(aug, file = "aug_summerLM.csv", row.names = TRUE)

summary(summerLM)
glances(summerLM)
varcomp(summerLM)

plot(meltLM, which = 1:6)

loocv(winterLM)
loocv(meltLM)
loocv(summerLM)
library(SSN2)
library(dplyr)
library(tidyverse)
library(parallel)
library(ggplot2)
library(dplyr)

setwd("~/Downloads/SouthForkPayette_SSN")

sfp <- ssn_import(
  path = "13_SSN_MODEL/Output/SSN1.ssn",
  overwrite = TRUE
)
#####################################################################################################

sfp$obs$SSC_mg_L_adj <- ifelse(sfp$obs$SSC_mg_L == 0, 0.025, sfp$obs$SSC_mg_L)
sfp_drop <- sfp # copy 
sfp_drop$obs <- sfp_drop$obs[-566, ] # drops alder creek 6000 value
sfp_drop$obs <- sfp_drop$obs[-75, ] # drops chapman cr 2000 value

# the largest SSC values and their row numbers
obs <- st_drop_geometry(sfp_drop$obs)
top <- obs[order(-obs$SSC_mg_L), c("site", "datetime", "SSC_mg_L")][1:10, ]
top

sfp_drop$obs$flow_recency_sq   <- sfp_drop$obs$flow_recency^2
sfp_drop$obs$flow_proximity_sq <- sfp_drop$obs$flow_proximity^2
sfp_drop$obs$snapdist_sq       <- sfp_drop$obs$snapdist^2

#####################################################################################################

ssn_create_distmat(sfp_drop, overwrite = TRUE)

temporal_vars <- c(
  "Discharge.cfs.",
  "flow_recency_sq",
  "precip_prev_48h",
  "days_since_fire_end"
)

spatial_vars <- c(
  "slope",
  "Kw_whole",
  "Kf_fine",
  "ws_area_km2",
  "sbs_pct_burned",
  "sbs_pct_mod_high",
  "sbs_pct_high",
  "LC_Barren_Land",
  "LC_Evergreen_Forest",
  "LC_Shrub_Scrub",
  "LC_Grassland_Herbaceous"
)

# Check variables exist
all_vars <- c(
  "SSC_mg_L_adj",
  temporal_vars,
  spatial_vars
)

missing_vars <- setdiff(all_vars, ssn_names(sfp_drop)$obs)

if (length(missing_vars) > 0) {
  stop(
    "Missing variables: ",
    paste(missing_vars, collapse = ", ")
  )
}

# ==========================================
# 2. Prepare common dataset
# ==========================================

obs <- sf::st_drop_geometry(sfp_drop$obs)

keep <- complete.cases(obs[, all_vars])

# Copy SSN object
sfp_compare <- sfp_drop

# Retain only complete observations
sfp_compare$obs <- sfp_compare$obs[keep, ]

cat(
  "Observations retained:",
  nrow(sfp_compare$obs),
  "of",
  nrow(sfp_drop$obs),
  "\n"
)

# Recalculate distance matrices for the filtered object
ssn_create_distmat(sfp_compare, overwrite = TRUE)

# ==========================================
# 3. Model fitting function
# ==========================================

fit_model <- function(formula) {
  ssn_glm(
    formula = formula,
    ssn.object = sfp_compare,
    family = "Gamma",
    tailup_type = "exponential",
    taildown_type = "none",
    euclid_type = "none",
    additive = "afvArea",
    random = ~as.factor(locID),
    estmethod = "ml"
  )
}

# ==========================================
# 4. Fit temporal baseline
# ==========================================

base_formula <- reformulate(
  temporal_vars,
  response = "SSC_mg_L_adj"
)

base_model <- fit_model(base_formula)
base_aic <- AIC(base_model)

# ==========================================
# 5. Fit each spatial predictor
# ==========================================

results <- lapply(spatial_vars, function(v) {

  cat("Fitting:", v, "\n")

  f <- update(
    base_formula,
    paste(". ~ . +", v)
  )

  tryCatch({

    m <- fit_model(f)

    data.frame(
      Variable = v,
      AIC = as.numeric(AIC(m)),
      Delta_AIC = as.numeric(AIC(m) - base_aic),
      Status = "OK"
    )

  }, error = function(e) {

    data.frame(
      Variable = v,
      AIC = NA_real_,
      Delta_AIC = NA_real_,
      Status = conditionMessage(e)
    )

  })
})

# ==========================================
# 6. Rank and print results
# ==========================================

ranking <- bind_rows(results) %>%
  arrange(Delta_AIC) %>%
  mutate(
    Rank = row_number(),
    Improvement = case_when(
      Delta_AIC < -2 ~ "Meaningful improvement",
      Delta_AIC < 0  ~ "Small improvement",
      TRUE ~ "No improvement"
    )
  ) %>%
  select(
    Rank,
    Variable,
    AIC,
    Delta_AIC,
    Improvement,
    Status
  )

cat("\nTEMPORAL BASELINE AIC:", base_aic, "\n\n")

print(ranking, row.names = FALSE)

# Save results
write.csv(
  ranking,
  "spatial_predictor_ranking.csv",
  row.names = FALSE
)
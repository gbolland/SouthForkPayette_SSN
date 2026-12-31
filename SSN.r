library(SSN2)
library(sf)
library(tidyverse)
library(parallel)
library(ggplot2)
library(dplyr)

setwd("~/Downloads/SouthForkPayette_SSN")

sfp <- ssn_import(
  path = "13_SSN_MODEL/Output/SSN1.ssn",
  overwrite = TRUE
)

summary(sfp)
#####################################################################################################
sfp$obs$SSC_mg_L_adj <- ifelse(sfp$obs$SSC_mg_L == 0, 0.24, sfp$obs$SSC_mg_L)
sfp_drop <- sfp # copy 
# sfp_drop$obs <- sfp_drop$obs[-596, ] # drops alder creek 6000 value

sfp_drop$obs$log_SSC <- log(sfp_drop$obs$SSC_mg_L_adj) # uses log transform of SSC
# sfp_drop$obs$log_discharge <- log(sfp_drop$obs$Discharge.cfs.) # uses log of discharge
sfp_drop$obs$log_ws_area_km2 <- log(sfp_drop$obs$ws_area_km2) # uses log of watershed area

#log plus one of days since fire end 
sfp_drop$obs$log_days_since_fire_end <- log1p(sfp_drop$obs$days_since_fire_end)

# the largest SSC values and their row numbers
obs <- st_drop_geometry(sfp_drop$obs)
top <- obs[order(-obs$SSC_mg_L), c("site", "datetime", "SSC_mg_L")][1:10, ]
top

sfp_drop$obs$flow_recency_sq   <- sfp_drop$obs$flow_recency^2
sfp_drop$obs$flow_proximity_sq <- sfp_drop$obs$flow_proximity^2
sfp_drop$obs$flow_to_stream_sq <- sfp_drop$obs$flow_to_stream^2

#####################################################################################################

ssn_create_distmat(sfp_drop, overwrite = TRUE)

lmModel <- ssn_lm(
  formula = log_SSC ~ Discharge.cfs. + flow_recency + df_prox_25km + compiled_precip_48h + 
  sbs_pct_mod_high + log_days_since_fire_end + clay_pct,
  sfp_drop,
  tailup_type = "exponential", taildown_type = "spherical", euclid_type = "gaussian",
  additive = "afvArea",
  estmethod = 'reml',
  random = ~as.factor(locID)
)

summary(lmModel)
varcomp(lmModel)
glances(lmModel)
plot(lmModel, which = 1:6)

aug <- augment(lmModel)
print(aug)
write.csv(aug, file = "augmented_model_data.csv", row.names = TRUE)

top <- aug[order(-aug$.cooksd), c(".cooksd", "SSC_mg_L","flow_recency", "flow_proximity", "datetime")][1:10, ]
top

###################################################################################################
# Flow-to-stream distance half-distance comparison (flow_recency and df_prox_25km fixed)
###################################################################################################
###################################################################################################
# Flow-to-stream distance half-distance comparison (flow_recency and df_prox_25km fixed)
###################################################################################################

obs_names <- names(st_drop_geometry(sfp_drop$obs))
rec_vars  <- grep("^df_rec_", obs_names, value = TRUE)

PROX_FIXED <- "df_prox_25km"

# fixed-effects terms shared by every model (everything except the recency term)
base_terms_rec <- c("Discharge.cfs.", PROX_FIXED, "precip_prev_48h",
                    "sbs_pct_mod_high", "log_days_since_fire_end",
                    "log_ws_area_km2", "clay_pct", "ws_slope_mean_pct")

# candidates: no recency, the original flow_recency, and each df_rec_* column
candidates_rec <- c("none", "flow_recency", rec_vars)

fit_rec <- function(rec_term) {
  terms <- if (rec_term == "none") base_terms_rec else c(base_terms_rec, rec_term)
  f <- as.formula(paste("log_SSC ~", paste0("`", terms, "`", collapse = " + ")))

  m <- tryCatch(
    ssn_lm(
      formula = f,
      ssn.object = sfp_drop,
      tailup_type = "exponential", taildown_type = "spherical", euclid_type = "gaussian",
      additive = "afvArea",
      estmethod = "ml",               # ML so AICc is comparable across different fixed effects
      random = ~as.factor(locID)
    ),
    error = function(e) {
      message("Model failed for ", rec_term, ": ", conditionMessage(e))
      NULL
    }
  )
  if (is.null(m)) return(NULL)

  g <- glances(m)
  out <- data.frame(
    recency   = rec_term,
    n         = g$n,
    AIC       = g$AIC,
    AICc      = g$AICc,
    logLik    = g$logLik,
    pseudo_R2 = g$pseudo.r.squared
  )

  # estimate and p-value for the recency term (strip backticks in case tidy() keeps them)
  if (rec_term != "none") {
    tt  <- tidy(m)
    row <- tt[gsub("`", "", tt$term) == rec_term, ]
    out$rec_est <- row$estimate
    out$rec_p   <- row$p.value
  } else {
    out$rec_est <- NA_real_
    out$rec_p   <- NA_real_
  }
  out
}

rec_results <- lapply(candidates_rec, function(r) {
  message("Fitting: ", r)
  fit_rec(r)
})
rec_results <- do.call(rbind, rec_results)

# rank by AICc (lower = better)
rec_results$delta_AICc <- rec_results$AICc - min(rec_results$AICc)
rec_results <- rec_results[order(rec_results$AICc), ]
print(rec_results, row.names = FALSE)

# sanity check: AICc is only comparable if every model used the same rows
if (length(unique(rec_results$n)) > 1) {
  warning("Models used different numbers of observations (NAs dropped). AICc comparison is not valid until n matches.")
}

write.csv(rec_results, "recency_model_comparison.csv", row.names = FALSE)

# quick plot of delta AICc
ggplot(rec_results, aes(x = reorder(recency, delta_AICc), y = delta_AICc)) +
  geom_col() +
  coord_flip() +
  labs(x = NULL, y = "Delta AICc",
       title = "Recency comparison") +
  theme_minimal()


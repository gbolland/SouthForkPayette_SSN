
###################################################################################################
# Proximity half-distance comparison (flow_recency held fixed)
###################################################################################################

obs_names <- names(st_drop_geometry(sfp_drop$obs))
prox_vars <- grep("^df_prox_", obs_names, value = TRUE)

# fixed-effects terms shared by every model (everything except the proximity term)
base_terms <- c("Discharge.cfs.", "flow_recency", "precip_prev_48h",
                "sbs_pct_mod_high", "log_days_since_fire_end",
                "log_ws_area_km2", "clay_pct", "ws_slope_mean_pct")

# candidates: no proximity, the original flow_proximity, and each df_prox_* column
# (backticks are needed because names like df_prox_0.5km contain a period)
candidates <- c("none", "flow_proximity", prox_vars)

fit_prox <- function(prox_term) {
  terms <- if (prox_term == "none") base_terms else c(base_terms, prox_term)
  f <- as.formula(paste("log_SSC ~", paste0("`", terms, "`", collapse = " + ")))

  m <- tryCatch(
    ssn_lm(
      formula = f,
      ssn.object = sfp_drop,
      tailup_type = "exponential", taildown_type = "spherical", euclid_type = "gaussian",
      additive = "afvArea",
      estmethod = "ml",               # ML, not REML: REML likelihoods can't be compared across different fixed effects
      random = ~as.factor(locID)
    ),
    error = function(e) {
      message("Model failed for ", prox_term, ": ", conditionMessage(e))
      NULL
    }
  )
  if (is.null(m)) return(NULL)

  g <- glances(m)
  out <- data.frame(
    proximity = prox_term,
    n         = g$n,
    AIC       = g$AIC,
    AICc      = g$AICc,
    logLik    = g$logLik,
    pseudo_R2 = g$pseudo.r.squared
  )

  # estimate and p-value for the proximity term itself
  if (prox_term != "none") {
    tt <- tidy(m)
    row <- tt[tt$term == prox_term, ]
    out$prox_est <- row$estimate
    out$prox_p   <- row$p.value
  } else {
    out$prox_est <- NA_real_
    out$prox_p   <- NA_real_
  }
  out
}

prox_results <- lapply(candidates, function(p) {
  message("Fitting: ", p)
  fit_prox(p)
})
prox_results <- do.call(rbind, prox_results)

# rank by AICc (lower = better)
prox_results$delta_AICc <- prox_results$AICc - min(prox_results$AICc)
prox_results <- prox_results[order(prox_results$AICc), ]
print(prox_results, row.names = FALSE)

# sanity check: AIC is only comparable if every model used the same rows
if (length(unique(prox_results$n)) > 1) {
  warning("Models used different numbers of observations (NAs dropped). AIC comparison is not valid until n matches.")
}

write.csv(prox_results, "proximity_model_comparison.csv", row.names = FALSE)

# quick plot of delta AICc
ggplot(prox_results, aes(x = reorder(proximity, delta_AICc), y = delta_AICc)) +
  geom_col() +
  coord_flip() +
  labs(x = NULL, y = "Delta AICc ",
       title = "Proximity comparison") +
  theme_minimal()



##############################################################################
###################################################################################################
# Recency half-life comparison (proximity fixed at df_prox_25km)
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
       title = "Recency comparison (proximity = 25 km)") +
  theme_minimal()


############################################################################################

obs_names   <- names(st_drop_geometry(sfp_drop$obs))
stream_vars <- grep("^df_stream_", obs_names, value = TRUE)

PROX_FIXED <- "df_prox_25km"
REC_FIXED  <- "flow_recency"

# fixed-effects terms shared by every model (everything except the stream-distance term)
base_terms_str <- c("Discharge.cfs.", REC_FIXED, PROX_FIXED, "precip_prev_48h",
                    "sbs_pct_mod_high", "log_days_since_fire_end", "clay_pct")

# candidates: no stream term, the original flow_to_stream_inv, and each df_stream_* column
candidates_str <- c("none", "flow_to_stream_inv", stream_vars)

fit_str <- function(str_term) {
  terms <- if (str_term == "none") base_terms_str else c(base_terms_str, str_term)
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
      message("Model failed for ", str_term, ": ", conditionMessage(e))
      NULL
    }
  )
  if (is.null(m)) return(NULL)

  g <- glances(m)
  out <- data.frame(
    stream_term = str_term,
    n           = g$n,
    AIC         = g$AIC,
    AICc        = g$AICc,
    logLik      = g$logLik,
    pseudo_R2   = g$pseudo.r.squared
  )

  # estimate and p-value for the stream-distance term (strip backticks in case tidy() keeps them)
  if (str_term != "none") {
    tt  <- tidy(m)
    row <- tt[gsub("`", "", tt$term) == str_term, ]
    out$str_est <- row$estimate
    out$str_p   <- row$p.value
  } else {
    out$str_est <- NA_real_
    out$str_p   <- NA_real_
  }
  out
}

str_results <- lapply(candidates_str, function(s) {
  message("Fitting: ", s)
  fit_str(s)
})
str_results <- do.call(rbind, str_results)

# rank by AICc (lower = better)
str_results$delta_AICc <- str_results$AICc - min(str_results$AICc)
str_results <- str_results[order(str_results$AICc), ]
print(str_results, row.names = FALSE)

# sanity check: AICc is only comparable if every model used the same rows
if (length(unique(str_results$n)) > 1) {
  warning("Models used different numbers of observations (NAs dropped). AICc comparison is not valid until n matches.")
}

write.csv(str_results, "stream_dist_model_comparison.csv", row.names = FALSE)

# quick plot of delta AICc
ggplot(str_results, aes(x = reorder(stream_term, delta_AICc), y = delta_AICc)) +
  geom_col() +
  coord_flip() +
  labs(x = NULL, y = "Delta AICc",
       title = "Flow-to-stream distance comparison") +
  theme_minimal()

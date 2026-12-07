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

sfp$obs$SSC_mg_L_adj <- ifelse(sfp$obs$SSC_mg_L == 0, 0.05, sfp$obs$SSC_mg_L)
sfp_drop <- sfp # copy 
sfp_drop$obs <- sfp_drop$obs[-596, ] # drops alder creek 6000 value

#log plus one of days since fire end 
sfp_drop$obs$log_days_since_fire_end <- log1p(sfp_drop$obs$days_since_fire_end)

#relative discharge 
sfp_drop$obs$discharge_adj <- sfp_drop$obs$Discharge.cfs. * sfp_drop$obs$ws_area_km2

# the largest SSC values and their row numbers
obs <- st_drop_geometry(sfp_drop$obs)
top <- obs[order(-obs$SSC_mg_L), c("site", "datetime", "SSC_mg_L")][1:10, ]
top

sfp_drop$obs$flow_recency_sq   <- sfp_drop$obs$flow_recency^2
sfp_drop$obs$flow_proximity_sq <- sfp_drop$obs$flow_proximity^2
sfp_drop$obs$flow_to_stream_inv_sq <- sfp_drop$obs$flow_to_stream_inv^2

#####################################################################################################

ssn_create_distmat(sfp_drop, overwrite = TRUE)

glmModel <- ssn_glm(
  formula = SSC_mg_L_adj ~ Discharge.cfs. + flow_recency + flow_proximity + precip_prev_48h + Kw_whole +
  sbs_pct_mod_high + log_days_since_fire_end,
  sfp_drop,
  family = "Gamma",
  tailup_type = "exponential", taildown_type = "none", euclid_type = "none",
  additive = "afvArea",
  random = ~as.factor(locID)
)

summary(glmModel)
varcomp(glmModel)
glances(glmModel)
plot(glmModel, which = 1:6)

aug <- augment(glmModel)
print(aug)
write.csv(aug, file = "augmented_model_data.csv", row.names = TRUE)

top <- aug[order(-aug$.cooksd), c(".cooksd", "SSC_mg_L_adj","flow_recency", "flow_proximity")][1:10, ]
top

# predictions <- loocv(lmModel,ccv_predict = TRUE) # can make predictions at sampling points w/o prediction points

#####################################################################################################

# n <- 25  # how many lowest and highest residuals to flag

# aug <- augment(glmModel)
# aug$locID <- sfp_drop$obs$locID

# aug$group <- "other"
# aug$group[order(aug$.std.resid)[1:n]] <- "lowest"
# aug$group[order(aug$.std.resid, decreasing = TRUE)[1:n]] <- "highest"

# # Counts per site
# site_counts <- aug |>
#   st_drop_geometry() |>
#   group_by(locID) |>
#   summarise(n_total = n(),
#             n_low   = sum(group == "lowest"),
#             n_high  = sum(group == "highest"),
#             net     = n_high - n_low,   # + = mostly underpredicted, - = mostly overpredicted
#             .groups = "drop")

# print(site_counts, n = Inf)

# # One point per site
# site_geom <- aug |>
#   group_by(locID) |>
#   slice(1) |>
#   ungroup() |>
#   select(locID)

# site_map <- left_join(site_geom, site_counts, by = "locID")

# # Map: label is "low / high", color shows which direction dominates
# ggplot() +
#   geom_sf(data = sfp_drop$edges, color = "grey80") +
#   geom_sf(data = site_map, aes(color = net), size = 5) +
#   geom_sf_text(data = site_map, aes(label = paste0(n_low, " / ", n_high)),
#                size = 3, nudge_y = 400) +
#   scale_color_gradient2(low = "blue", mid = "grey70", high = "red",
#                         midpoint = 0, name = "High - Low") +
#   labs(title = "Flagged residuals per site (low / high)") +
#   theme_minimal()

# # Bar chart: low vs high side by side for each site
# site_counts |>
#   select(locID, n_low, n_high) |>
#   pivot_longer(c(n_low, n_high), names_to = "type", values_to = "count") |>
#   mutate(type = recode(type, n_low = "lowest", n_high = "highest")) |>
#   ggplot(aes(x = as.factor(locID), y = count, fill = type)) +
#   geom_col(position = "dodge") +
#   scale_fill_manual(values = c(lowest = "blue", highest = "red"), name = NULL) +
#   labs(x = "Site", y = "# flagged observations") +
#   theme_minimal()


# obs <- sf::st_drop_geometry(sfp_drop$obs)
# ggplot(obs, aes(x = days_since_fire_end, y = SSC_mg_L)) +
#   geom_point(alpha = 0.4) +
#   geom_smooth(method = "loess", se = TRUE, color = "red") +
#   scale_y_log10() +
#   labs(x = "Days since fire end", y = "SSC (mg/L, log scale)") +
#   theme_minimal()
# ggplot(obs, aes(days_since_fire_end, SSC_mg_L, color = Discharge.cfs.)) +
#   geom_point(alpha = 0.7) +
#   scale_y_log10() +
#   scale_color_viridis_c(trans = "log10") +
#   theme_minimal()
# res <- augment(glmModel)
# obs$resid <- res$.resid   # or .std.resid
# ggplot(obs, aes(days_since_fire_end, resid)) +
#   geom_hline(yintercept = 0, color = "grey") +
#   geom_point(alpha = 0.4) +
#   geom_smooth(method = "loess", color = "red") +
#   theme_minimal()
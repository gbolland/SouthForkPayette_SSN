# ---- Slide figures: coefficient plot + variance partitioning ----
library(SSN2)
library(broom)
library(dplyr)
library(ggplot2)

mod <- meltLM   # swap in whichever model you go with

# =========================================================
# 1. Coefficient plot (significant predictors only)
# =========================================================

# Display order, top to bottom (terms not in the model are ignored)
label_order <- c(
  "log_ws_area_km2"         = "Watershed area",
  "days_since_fire_end"     = "Time since fire",
  "log_days_since_fire_end" = "Time since fire",   # harmless if not in the model
  "precip_prev_48h"         = "Precipitation (prev. 48 h)",
  "flow_recency"            = "Debris flow recency",
  "flow_proximity"          = "Debris flow proximity",
  "Discharge.cfs."          = "Discharge",
  "sbs_pct_mod_high"        = "Burn severity",
  "LC_Evergreen_Forest"     = "Evergreen forest cover",
  "Kw_whole"                = "Kw (whole)",
  "flow_to_stream"          = "Flow to stream"
)

# SD of each predictor, taken from the model's design matrix
X     <- model.matrix(mod)
sd_of <- apply(X, 2, sd, na.rm = TRUE)

coef_all <- tidy(mod) |>
  filter(term %in% names(label_order)) |>
  mutate(
    sd_x    = sd_of[term],
    est_std = estimate * sd_x,
    lo      = (estimate - 1.96 * std.error) * sd_x,
    hi      = (estimate + 1.96 * std.error) * sd_x,
    label   = label_order[term],
    sig     = p.value < 0.05
  )

coef_df <- coef_all |>
  filter(sig) |>
  mutate(label = factor(label, levels = rev(unique(unname(label_order)))))

# Text to paste under the figure on the slide
not_sig <- coef_all |> filter(!sig)
cat("Not significant: ",
    if (nrow(not_sig) == 0) "none" else paste(not_sig$label, collapse = ", "),
    "\n", sep = "")

p_coef <- ggplot(coef_df, aes(x = est_std, y = label)) +
  geom_vline(xintercept = 0, linetype = "dashed", colour = "grey50") +
  geom_linerange(aes(xmin = lo, xmax = hi), linewidth = 1, colour = "#D64309") +
  geom_point(size = 3.5, colour = "#D64309") +
  labs(x = NULL, y = NULL) +
  theme_minimal(base_size = 16) +
  theme(panel.grid.major.y = element_blank())

# =========================================================
# 2. Variance partitioning bar (all components)
# =========================================================

vc_labels <- c(
  "Covariates (PR-sq)"   = "Covariates",
  "tailup_de"            = "Tail-up (upstream connectivity)",
  "taildown_de"          = "Tail-down (downstream connectivity)",
  "euclid_de"            = "Euclidean (straight-line distance)",
  "nugget"               = "Nugget (unexplained)",
  "1 | as.factor(locID)" = "Site random effect"
)

vc <- varcomp(mod) |>
  mutate(component = factor(vc_labels[varcomp], levels = rev(unname(vc_labels))))

p_var <- ggplot(vc, aes(x = proportion, y = "Variance", fill = component)) +
  geom_col(width = 0.6, colour = "white") +
  scale_x_continuous(limits = c(0, 1), expand = c(0, 0)) +
  scale_fill_manual(values = c(
    "Covariates"                          = "#D64309",
    "Tail-up (upstream connectivity)"     = "#0033A0",
    "Tail-down (downstream connectivity)" = "#5B7FD1",
    "Euclidean (straight-line distance)"  = "#9DB3E6",
    "Site random effect"                  = "grey40",
    "Nugget (unexplained)"                = "grey75"
  ), breaks = unname(vc_labels), name = NULL) +
  labs(x = NULL, y = NULL) +
  theme_minimal(base_size = 16) +
  theme(axis.text  = element_blank(),
        axis.title = element_blank(),
        panel.grid = element_blank(),
        legend.position = "bottom",
        plot.margin = margin(10, 20, 10, 20)) +
  guides(fill = guide_legend(nrow = 3))

# =========================================================
# 3. View and save
# =========================================================
p_coef
p_var

ggsave("model_coef_plot.png", p_coef, width = 7, height = 2.25, dpi = 300, bg = "white")
ggsave("model_varcomp.png",   p_var,  width = 7, height = 3,   dpi = 300, bg = "white")
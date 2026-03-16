#!/usr/bin/env Rscript

suppressPackageStartupMessages(library(readxl))

options(stringsAsFactors = FALSE, scipen = 999)
set.seed(20260312)

get_script_path <- function() {
  args <- commandArgs(trailingOnly = FALSE)
  file_arg <- grep("^--file=", args, value = TRUE)
  if (length(file_arg) > 0) {
    return(normalizePath(sub("^--file=", "", file_arg[1]), winslash = "/", mustWork = TRUE))
  }
  normalizePath(file.path(getwd(), "R", "run_climate_capital_allocation.R"), winslash = "/", mustWork = FALSE)
}

script_path <- get_script_path()
project_root <- normalizePath(file.path(dirname(script_path), ".."), winslash = "/", mustWork = TRUE)
data_dir <- file.path(project_root, "ngfs")
fig_dir <- file.path(project_root, "outputs", "figures")
table_dir <- file.path(project_root, "outputs", "tables")
dir.create(fig_dir, recursive = TRUE, showWarnings = FALSE)
dir.create(table_dir, recursive = TRUE, showWarnings = FALSE)

cfg <- list(
  n_obligors = 1000L,
  maturity_years = 5,
  analysis_year = "2027",
  reference_lambda = 0.03,
  risk_free_rate = 0.02,
  average_production = 1.0,
  diversification_cap = 0.05,
  capital_budget = 100,
  p0 = 0,
  alpha = c(0, 0, 0),
  beta = c(0.1, 0.5, 0.8),
  climate_weights = c(1 / 3, 1 / 3, 1 / 3),
  quadrature_upper = 30,
  quadrature_points = 256L,
  monte_carlo_draws = 5000L,
  north_america_regions = c("Canada - CAN", "Mexico - MEX")
)

message("Loading NGFS inputs from ", data_dir)

normalize_sector <- function(x) {
  x <- trimws(x)
  gsub("\\s+", " ", x)
}

winsorize <- function(x, probs = c(0.05, 0.95)) {
  if (all(is.na(x))) {
    return(x)
  }
  qs <- quantile(x, probs = probs, na.rm = TRUE, type = 8)
  pmin(pmax(x, qs[[1]]), qs[[2]])
}

quadrature_grid <- function(upper, n) {
  u <- seq(0, upper, length.out = n)
  w <- rep(upper / (n - 1), n)
  w[c(1, n)] <- w[c(1, n)] / 2
  list(u = u, w = w)
}

quad <- quadrature_grid(cfg$quadrature_upper, cfg$quadrature_points)

prepare_direct_impacts <- function(path, raw_scenario, scenario_label, regions, year_col) {
  raw <- read_excel(path)
  raw <- raw[raw$Scenario == raw_scenario, c("Region", "Variable", year_col)]
  raw[[year_col]] <- as.numeric(raw[[year_col]])

  parts <- strsplit(raw$Variable, "|", fixed = TRUE)
  parsed <- data.frame(
    Region = raw$Region,
    shock = vapply(parts, function(p) p[[1]], character(1)),
    hazard = vapply(parts, function(p) p[[2]], character(1)),
    sector = normalize_sector(vapply(parts, function(p) tail(p, 1), character(1))),
    value = raw[[year_col]],
    stringsAsFactors = FALSE
  )

  regional <- parsed[parsed$Region %in% regions, ]
  scope <- "north_america"
  if (nrow(regional) == 0 || all(abs(regional$value) < 1e-12, na.rm = TRUE)) {
    regional <- parsed
    scope <- "global_fallback"
  }

  regional$shock[regional$shock == "labour_productivity_loss"] <- "productivity_loss"
  region_sector_shock <- aggregate(value ~ Region + sector + shock, data = regional, FUN = sum, na.rm = TRUE)
  sector_shock <- aggregate(value ~ sector + shock, data = region_sector_shock, FUN = mean, na.rm = TRUE)

  sectors <- sort(unique(sector_shock$sector))
  lookup <- split(sector_shock$value, interaction(sector_shock$sector, sector_shock$shock, drop = TRUE))
  fetch <- function(sector, shock) {
    key <- paste(sector, shock, sep = ".")
    if (!is.null(lookup[[key]])) lookup[[key]][[1]] else 0
  }

  out <- data.frame(
    scenario = scenario_label,
    sector = sectors,
    theta_1_raw = vapply(sectors, fetch, numeric(1), shock = "productivity_loss"),
    theta_2_raw = vapply(sectors, fetch, numeric(1), shock = "production_lost"),
    theta_3_raw = vapply(sectors, fetch, numeric(1), shock = "capital_destruction"),
    source_scope = scope,
    stringsAsFactors = FALSE
  )

  out$theta_1 <- -(out$theta_1_raw / 100)
  out$theta_2 <- -(out$theta_2_raw / 100)
  out$theta_3 <- -(out$theta_3_raw / 100)
  out$epl_fraction <- 0.00001
  out
}

prepare_climacred <- function(path, raw_scenario, scenario_label, regions, year_col) {
  raw <- read_excel(path)
  keep_prefix <- c(
    "corporate_bond_spread_adjustment",
    "corporate_bond_price_rel_adjustment",
    "equity_relative_adjustment",
    "baseline_pd",
    "pd_adjustment"
  )
  raw <- raw[
    raw$Scenario == raw_scenario &
      raw$Region %in% regions &
      Reduce(`|`, lapply(keep_prefix, function(prefix) startsWith(raw$Variable, prefix))),
    c("Region", "Variable", year_col)
  ]
  raw[[year_col]] <- as.numeric(raw[[year_col]])

  parts <- strsplit(raw$Variable, "|", fixed = TRUE)
  parsed <- data.frame(
    Region = raw$Region,
    shock = vapply(parts, function(p) p[[1]], character(1)),
    sector = normalize_sector(vapply(parts, function(p) p[[2]], character(1))),
    value = raw[[year_col]],
    stringsAsFactors = FALSE
  )

  sector_shock <- aggregate(value ~ sector + shock, data = parsed, FUN = mean, na.rm = TRUE)
  sectors <- sort(unique(sector_shock$sector))
  lookup <- split(sector_shock$value, interaction(sector_shock$sector, sector_shock$shock, drop = TRUE))
  fetch <- function(sector, shock) {
    key <- paste(sector, shock, sep = ".")
    if (!is.null(lookup[[key]])) lookup[[key]][[1]] else 0
  }

  raw_spread <- vapply(sectors, fetch, numeric(1), shock = "corporate_bond_spread_adjustment")
  raw_price <- vapply(sectors, fetch, numeric(1), shock = "corporate_bond_price_rel_adjustment")
  raw_equity <- vapply(sectors, fetch, numeric(1), shock = "equity_relative_adjustment")
  raw_baseline_pd <- vapply(sectors, fetch, numeric(1), shock = "baseline_pd")
  raw_pd_adjustment <- vapply(sectors, fetch, numeric(1), shock = "pd_adjustment")

  raw_spread <- winsorize(raw_spread)
  raw_price <- winsorize(raw_price)
  raw_equity <- winsorize(raw_equity)

  data.frame(
    scenario = scenario_label,
    sector = sectors,
    theta_1_raw = raw_spread,
    theta_2_raw = raw_price,
    theta_3_raw = raw_equity,
    theta_1 = -(raw_spread / 100),
    theta_2 = raw_price / 100,
    theta_3 = raw_equity / 100,
    ngfs_pd_proxy = pmax(0, raw_baseline_pd + raw_pd_adjustment) / 100,
    source_scope = "north_america",
    epl_fraction = 0.00001,
    stringsAsFactors = FALSE
  )
}

daps_inputs <- prepare_direct_impacts(
  file.path(data_dir, "direct_impacts_daps_IIASA_2025_07_02.xlsx"),
  raw_scenario = "DAPS_NAM",
  scenario_label = "DAPS",
  regions = cfg$north_america_regions,
  year_col = cfg$analysis_year
)

dire_inputs <- prepare_direct_impacts(
  file.path(data_dir, "direct_impacts_dire_IIASA_2025_07_02.xlsx"),
  raw_scenario = "DiRe",
  scenario_label = "DiRe",
  regions = cfg$north_america_regions,
  year_col = cfg$analysis_year
)

hwtp_inputs <- prepare_climacred(
  file.path(data_dir, "CLIMACRED_IIASA_2025_07_02.xlsx"),
  raw_scenario = "HWTP",
  scenario_label = "HWTP",
  regions = cfg$north_america_regions,
  year_col = cfg$analysis_year
)

swuc_inputs <- prepare_climacred(
  file.path(data_dir, "CLIMACRED_IIASA_2025_07_02.xlsx"),
  raw_scenario = "SWUC",
  scenario_label = "SWUC",
  regions = cfg$north_america_regions,
  year_col = cfg$analysis_year
)

scenario_sector_inputs <- list(
  DAPS = daps_inputs,
  DiRe = dire_inputs,
  HWTP = hwtp_inputs,
  SWUC = swuc_inputs
)

common_sectors <- Reduce(intersect, lapply(scenario_sector_inputs, function(x) x$sector))
common_sectors <- sort(unique(common_sectors))

scenario_sector_inputs <- lapply(scenario_sector_inputs, function(x) {
  x <- x[x$sector %in% common_sectors, ]
  x[order(x$sector), ]
})

sector_feature_table <- data.frame(sector = common_sectors, stringsAsFactors = FALSE)
for (scenario_name in names(scenario_sector_inputs)) {
  df <- scenario_sector_inputs[[scenario_name]]
  names(df)[names(df) == "theta_1"] <- paste0(scenario_name, "_theta_1")
  names(df)[names(df) == "theta_2"] <- paste0(scenario_name, "_theta_2")
  names(df)[names(df) == "theta_3"] <- paste0(scenario_name, "_theta_3")
  sector_feature_table <- merge(
    sector_feature_table,
    df[, c("sector", paste0(scenario_name, "_theta_1"), paste0(scenario_name, "_theta_2"), paste0(scenario_name, "_theta_3"))],
    by = "sector",
    all.x = TRUE,
    sort = FALSE
  )
}

feature_matrix <- as.matrix(sector_feature_table[, setdiff(names(sector_feature_table), "sector")])
feature_matrix[is.na(feature_matrix)] <- 0
feature_sd <- apply(feature_matrix, 2, sd)
feature_sd[feature_sd == 0] <- 1
feature_matrix_scaled <- scale(feature_matrix, center = TRUE, scale = feature_sd)
sector_pca <- prcomp(feature_matrix_scaled, center = FALSE, scale. = FALSE)
pc_scores <- sector_pca$x[, 1:2, drop = FALSE]
pc_norm <- sqrt(rowSums(pc_scores^2))
pc_norm[pc_norm == 0] <- 1
pc_loadings <- pc_scores / pc_norm
rownames(pc_loadings) <- sector_feature_table$sector
explained <- sector_pca$sdev[1:2]^2
explained <- explained / sum(explained)
systemic_eigenvalues <- 3 * explained

portfolio <- data.frame(
  obligor_id = seq_len(cfg$n_obligors),
  sector = sample(common_sectors, size = cfg$n_obligors, replace = TRUE),
  p0 = cfg$p0,
  a = runif(cfg$n_obligors, min = 0, max = 0.5),
  b = runif(cfg$n_obligors, min = 1, max = 4),
  sigma = runif(cfg$n_obligors, min = 0.1, max = 0.5),
  rho = runif(cfg$n_obligors, min = -0.95, max = 0.95),
  stringsAsFactors = FALSE
)
portfolio$eta <- cfg$risk_free_rate + portfolio$a / portfolio$b
portfolio$u1 <- pc_loadings[portfolio$sector, 1]
portfolio$u2 <- pc_loadings[portfolio$sector, 2]

value_from_x_factory <- function(mu_theta, sigma_i, b_i, epl, cfg, quad) {
  decay <- exp(-b_i * quad$u)
  sigma_term <- (sigma_i^2) / (2 * b_i) * (1 - exp(-2 * b_i * quad$u))
  base_weight <- cfg$average_production * quad$w * exp(-cfg$risk_free_rate * quad$u + mu_theta + 0.5 * sigma_term)
  function(x) {
    sum(base_weight * exp(decay * x)) - epl
  }
}

compute_obligor_metrics <- function(obligor_row, g1, g2, nu, cfg, quad) {
  denom <- cfg$risk_free_rate + obligor_row[["b"]] - cfg$alpha
  gamma <- c(
    obligor_row[["theta_1"]],
    obligor_row[["theta_2"]],
    obligor_row[["theta_3"]]
  ) / (2 * cfg$beta * denom)

  mu_base <- obligor_row[["a"]] - obligor_row[["b"]] * obligor_row[["p0"]]
  mu_theta <- mu_base + sum(cfg$climate_weights * gamma)
  baseline_v0_factory <- value_from_x_factory(mu_base, obligor_row[["sigma"]], obligor_row[["b"]], 0, cfg, quad)
  v0_gross <- baseline_v0_factory(obligor_row[["p0"]])
  epl <- obligor_row[["epl_fraction"]] * v0_gross
  value_from_x <- value_from_x_factory(mu_theta, obligor_row[["sigma"]], obligor_row[["b"]], epl, cfg, quad)
  baseline_value_from_x <- value_from_x_factory(mu_base, obligor_row[["sigma"]], obligor_row[["b"]], epl, cfg, quad)

  sigma_idio <- obligor_row[["sigma"]] * sqrt(max(1 - obligor_row[["rho"]]^2, 1e-8))
  mu_x_base <- exp(-obligor_row[["b"]] * cfg$maturity_years) * obligor_row[["p0"]] + mu_base
  mu_x <- exp(-obligor_row[["b"]] * cfg$maturity_years) * obligor_row[["p0"]] + mu_theta
  ref_default_prob <- 1 - exp(-cfg$reference_lambda * cfg$maturity_years)
  x_threshold <- mu_x_base + sigma_idio * qnorm(ref_default_prob)
  barrier <- baseline_value_from_x(x_threshold)

  a_state <- (
    mu_x + sigma_idio * rnorm(cfg$monte_carlo_draws) - x_threshold
  ) / obligor_row[["sigma"]]
  x_state <- sqrt(nu[[1]]) * obligor_row[["u1"]] * g1 + sqrt(nu[[2]]) * obligor_row[["u2"]] * g2
  pd_hat <- mean(a_state <= x_state)

  c(
    mu_theta = mu_theta,
    gamma_1 = gamma[[1]],
    gamma_2 = gamma[[2]],
    gamma_3 = gamma[[3]],
    value_0 = value_from_x(obligor_row[["p0"]]),
    epl = epl,
    x_threshold = x_threshold,
    default_barrier = barrier,
    pd = pd_hat
  )
}

solve_linear_capital_allocation <- function(score, budget, cap_per_obligor) {
  allocation <- numeric(length(score))
  remaining <- budget
  for (idx in order(score, decreasing = TRUE)) {
    if (remaining <= 0) {
      break
    }
    alloc <- min(cap_per_obligor, remaining)
    allocation[[idx]] <- alloc
    remaining <- remaining - alloc
  }
  allocation
}

rbind_fill <- function(dfs) {
  all_names <- unique(unlist(lapply(dfs, names)))
  dfs <- lapply(dfs, function(df) {
    missing <- setdiff(all_names, names(df))
    for (name in missing) {
      df[[name]] <- NA
    }
    df[, all_names, drop = FALSE]
  })
  do.call(rbind, dfs)
}

scenario_results <- list()
g1_draws <- rnorm(cfg$monte_carlo_draws)
g2_draws <- rnorm(cfg$monte_carlo_draws)

for (scenario_name in names(scenario_sector_inputs)) {
  message("Running scenario ", scenario_name)
  scenario_df <- merge(
    portfolio,
    scenario_sector_inputs[[scenario_name]][, c("sector", "theta_1", "theta_2", "theta_3", "epl_fraction", "source_scope")],
    by = "sector",
    all.x = TRUE,
    sort = FALSE
  )
  scenario_df <- scenario_df[order(scenario_df$obligor_id), ]

  metrics <- do.call(
    rbind,
    lapply(seq_len(nrow(scenario_df)), function(i) {
      compute_obligor_metrics(scenario_df[i, , drop = FALSE], g1_draws, g2_draws, systemic_eigenvalues, cfg, quad)
    })
  )
  metrics <- as.data.frame(metrics)

  scenario_df <- cbind(scenario_df, metrics)
  scenario_df$scenario <- scenario_name
  scenario_df$score <- scenario_df$eta * (1 - scenario_df$pd)
  scenario_df$capital_allocation <- solve_linear_capital_allocation(
    score = scenario_df$score,
    budget = cfg$capital_budget,
    cap_per_obligor = cfg$diversification_cap * cfg$capital_budget
  )

  scenario_results[[scenario_name]] <- scenario_df
}

obligor_results <- do.call(rbind, scenario_results)
row.names(obligor_results) <- NULL

scenario_summary <- do.call(rbind, lapply(split(obligor_results, obligor_results$scenario), function(df) {
  data.frame(
    scenario = df$scenario[[1]],
    obligors = nrow(df),
    mean_mu_theta = mean(df$mu_theta),
    median_mu_theta = median(df$mu_theta),
    mean_pd = mean(df$pd),
    median_pd = median(df$pd),
    p95_pd = as.numeric(quantile(df$pd, 0.95)),
    allocated_obligors = sum(df$capital_allocation > 0),
    mean_eta = mean(df$eta),
    total_capital = sum(df$capital_allocation),
    source_scope = paste(sort(unique(df$source_scope)), collapse = ", "),
    stringsAsFactors = FALSE
  )
}))

sector_allocation <- do.call(rbind, lapply(split(obligor_results, obligor_results$scenario), function(df) {
  allocation <- aggregate(
    cbind(capital_allocation, pd, mu_theta, eta) ~ sector,
    data = df,
    FUN = mean
  )
  names(allocation)[names(allocation) == "capital_allocation"] <- "avg_capital_allocation"
  allocation$total_capital <- as.numeric(tapply(df$capital_allocation, df$sector, sum)[allocation$sector])
  allocation$obligor_count <- as.integer(table(df$sector)[allocation$sector])
  allocation$scenario <- df$scenario[[1]]
  allocation[order(-allocation$total_capital, allocation$sector), ]
}))
row.names(sector_allocation) <- NULL

write.csv(obligor_results, file.path(table_dir, "obligor_results.csv"), row.names = FALSE)
write.csv(scenario_summary, file.path(table_dir, "scenario_summary.csv"), row.names = FALSE)
write.csv(sector_allocation, file.path(table_dir, "sector_allocation_summary.csv"), row.names = FALSE)
write.csv(rbind_fill(scenario_sector_inputs), file.path(table_dir, "scenario_sector_inputs.csv"), row.names = FALSE)

plot_drift_boxplots <- function(results, out_dir) {
  palette <- grDevices::hcl.colors(4, "Blue-Red 3")
  for (scenario_name in names(results)) {
    df <- results[[scenario_name]]
    sector_order <- names(sort(tapply(df$mu_theta, df$sector, median), decreasing = TRUE))
    png(file.path(out_dir, paste0("drift_boxplot_", scenario_name, ".png")), width = 2200, height = 1400, res = 180)
    par(mar = c(13, 5, 4, 1))
    boxplot(
      mu_theta ~ factor(sector, levels = sector_order),
      data = df,
      outline = FALSE,
      las = 2,
      cex.axis = 0.7,
      col = palette[[match(scenario_name, names(results))]],
      main = paste("Climate-adjusted drifts by sector:", scenario_name),
      xlab = "",
      ylab = expression(tilde(mu)[theta])
    )
    abline(h = 0, lty = 2, col = "grey50")
    dev.off()
  }
}

plot_pd_histograms <- function(results, out_path) {
  palette <- grDevices::hcl.colors(4, "Blue-Red 3")
  png(out_path, width = 1800, height = 1400, res = 180)
  par(mfrow = c(2, 2), mar = c(4, 4, 3, 1))
  for (i in seq_along(results)) {
    scenario_name <- names(results)[[i]]
    df <- results[[scenario_name]]
    hist(
      df$pd,
      breaks = 30,
      col = palette[[i]],
      border = "white",
      main = paste("Default probabilities:", scenario_name),
      xlab = "Estimated PD",
      ylab = "Obligor count"
    )
    rug(df$pd, col = adjustcolor("black", alpha.f = 0.15))
  }
  dev.off()
}

plot_capital_allocations <- function(results, out_path) {
  palette <- grDevices::hcl.colors(4, "Blue-Red 3")
  png(out_path, width = 2000, height = 1500, res = 180)
  par(mfrow = c(2, 2), mar = c(8, 11, 3, 1))
  for (i in seq_along(results)) {
    scenario_name <- names(results)[[i]]
    df <- results[[scenario_name]]
    sector_totals <- sort(tapply(df$capital_allocation, df$sector, sum), decreasing = TRUE)
    sector_totals <- sector_totals[sector_totals > 0]
    barplot(
      rev(sector_totals),
      horiz = TRUE,
      las = 1,
      col = palette[[i]],
      main = paste("Capital allocation by sector:", scenario_name),
      xlab = "Allocated capital",
      border = NA
    )
  }
  dev.off()
}

plot_scenario_shock_heatmap <- function(inputs, out_path) {
  all_inputs <- rbind_fill(inputs)
  all_inputs$scenario <- factor(all_inputs$scenario, levels = names(inputs))
  all_inputs$sector <- factor(all_inputs$sector, levels = common_sectors)
  shock_score <- with(all_inputs, abs(theta_1) + abs(theta_2) + abs(theta_3))
  score_matrix <- xtabs(shock_score ~ sector + scenario, data = all_inputs)
  png(out_path, width = 1200, height = 1400, res = 180)
  par(mar = c(8, 14, 3, 2))
  image(
    t(score_matrix[nrow(score_matrix):1, ]),
    axes = FALSE,
    col = hcl.colors(64, "YlOrRd", rev = FALSE),
    main = "Sector-level climate shock intensity"
  )
  axis(1, at = seq(0, 1, length.out = ncol(score_matrix)), labels = colnames(score_matrix), las = 2)
  axis(2, at = seq(0, 1, length.out = nrow(score_matrix)), labels = rev(rownames(score_matrix)), las = 2, cex.axis = 0.6)
  dev.off()
}

plot_drift_boxplots(scenario_results, fig_dir)
plot_pd_histograms(scenario_results, file.path(fig_dir, "pd_histograms.png"))
plot_capital_allocations(scenario_results, file.path(fig_dir, "capital_allocations.png"))
plot_scenario_shock_heatmap(scenario_sector_inputs, file.path(fig_dir, "scenario_shock_heatmap.png"))

writeLines(
  c(
    "Climate-aware capital allocation analysis completed.",
    paste("Eta formula:", "eta = r + a / b"),
    paste("North America direct-impact fallback for DiRe:", unique(dire_inputs$source_scope)),
    paste("Outputs written to:", file.path(project_root, "outputs"))
  ),
  con = file.path(table_dir, "run_summary.txt")
)

message("Finished. Outputs written under ", file.path(project_root, "outputs"))

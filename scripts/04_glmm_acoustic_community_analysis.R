# Script 4: GLMM Analysis - Acoustic Indices as Predictors of Fish Community Patterns
# Based on Ferguson et al. 2023 methodology, adapted for rich seasonal data
# Following Alcocer et al. 2022 meta-analysis recommendations

# =============================================================================
# Setup and Libraries
# =============================================================================

library(tidyverse)
library(lme4)        # For GLMMs
library(lmerTest)    # For p-values in GLMMs
library(broom.mixed) # For tidy model outputs
library(performance) # For model diagnostics
library(effects)     # For effect plots
library(ggeffects)   # For prediction plots
library(corrplot)    # For correlation matrices
library(viridis)     # For color palettes
library(patchwork)   # For combining plots

# Create output directories
output_dir <- here::here("outputs", "04_glmm_analysis")
plots_dir <- file.path(output_dir, "plots")
tables_dir <- file.path(output_dir, "tables")

dir.create(output_dir, recursive = TRUE, showWarnings = FALSE)
dir.create(plots_dir, recursive = TRUE, showWarnings = FALSE)
dir.create(tables_dir, recursive = TRUE, showWarnings = FALSE)

# =============================================================================
# Load and Prepare Data
# =============================================================================

cat("Loading and preparing data...\n")

# Load acoustic indices (from Script 2)
acoustic_indices <- readRDS(here::here("outputs", "02_acoustic_indices", "acoustic_indices_combined.rds"))

# Load community metrics (from Script 3) 
community_metrics <- readRDS(here::here("outputs", "03_community_metrics", "community_metrics_combined.rds"))

# Load environmental data for binning
# Assuming this comes from your original data processing
# You may need to adjust this path based on your data structure
env_data <- readRDS(here::here("data", "processed", "environmental_data.rds")) # Adjust as needed

# =============================================================================
# Data Preparation Functions
# =============================================================================

#' Create temperature and depth bins for random effects
#' Following Alcocer recommendation to use binned continuous variables as random effects
create_environmental_bins <- function(data, n_bins = 5) {
  data %>%
    mutate(
      temp_bin = cut(temperature, breaks = n_bins, labels = paste0("T", 1:n_bins)),
      depth_bin = cut(depth, breaks = n_bins, labels = paste0("D", 1:n_bins))
    )
}

#' Merge all datasets with proper temporal alignment
prepare_analysis_dataset <- function(acoustic_indices, community_metrics, env_data) {
  cat("Merging datasets...\n")
  
  # Ensure consistent datetime formatting
  acoustic_indices <- acoustic_indices %>%
    mutate(datetime = as.POSIXct(datetime))
  
  community_metrics <- community_metrics %>%
    mutate(datetime = as.POSIXct(datetime))
  
  # Merge datasets
  combined_data <- acoustic_indices %>%
    left_join(community_metrics, by = c("station", "datetime")) %>%
    left_join(env_data, by = c("station", "datetime")) %>%
    # Create temporal grouping variables
    mutate(
      month = factor(month(datetime)),
      hour = factor(hour(datetime)),
      station = factor(station)
    ) %>%
    # Create environmental bins
    create_environmental_bins()
  
  # Remove rows with missing key variables
  complete_data <- combined_data %>%
    drop_na(any_of(c("station", "month", "hour", "temp_bin", "depth_bin")))
  
  cat(sprintf("Complete dataset: %d observations from %d stations\n", 
              nrow(complete_data), n_distinct(complete_data$station)))
  
  return(complete_data)
}

# =============================================================================
# GLMM Modeling Functions
# =============================================================================

#' Fit GLMM for a single community metric
#' Following the approach: CommunityMetric ~ AcousticIndices + RandomEffects
fit_community_glmm <- function(data, community_metric, acoustic_indices_to_use = NULL) {
  
  # Default acoustic indices based on Alcocer et al. findings (H, NDSI, ACI performed best)
  if (is.null(acoustic_indices_to_use)) {
    acoustic_indices_to_use <- c("H", "NDSI", "ACI", "ADI", "AEI", "BIO")
  }
  
  # Filter to available indices
  available_indices <- intersect(acoustic_indices_to_use, names(data))
  
  if (length(available_indices) == 0) {
    stop("No acoustic indices found in data")
  }
  
  # Create formula
  # Random effects: station (spatial), month (seasonal), hour (diel), temp_bin, depth_bin
  fixed_effects <- paste(available_indices, collapse = " + ")
  random_effects <- "(1|station) + (1|month) + (1|hour) + (1|temp_bin) + (1|depth_bin)"
  
  formula_str <- paste(community_metric, "~", fixed_effects, "+", random_effects)
  model_formula <- as.formula(formula_str)
  
  cat(sprintf("Fitting GLMM for %s with formula: %s\n", community_metric, formula_str))
  
  # Fit model with error handling
  tryCatch({
    model <- lmer(model_formula, data = data, REML = TRUE)
    
    # Store metadata
    attr(model, "community_metric") <- community_metric
    attr(model, "acoustic_indices") <- available_indices
    attr(model, "n_obs") <- nrow(data)
    attr(model, "n_stations") <- n_distinct(data$station)
    
    return(model)
  }, error = function(e) {
    cat(sprintf("Error fitting model for %s: %s\n", community_metric, e$message))
    return(NULL)
  })
}

#' Fit GLMMs for all community metrics
fit_all_community_models <- function(data) {
  # Identify community metric columns
  # Adjust these based on your actual community metric names
  community_metrics <- c("species_richness", "abundance", "diversity_index", 
                        "calling_activity", "dominant_species_prop")
  
  # Filter to available metrics
  available_metrics <- intersect(community_metrics, names(data))
  
  cat(sprintf("Fitting models for %d community metrics: %s\n", 
              length(available_metrics), paste(available_metrics, collapse = ", ")))
  
  # Fit models
  models <- map(available_metrics, ~fit_community_glmm(data, .x))
  names(models) <- available_metrics
  
  # Remove failed models
  models <- compact(models)
  
  cat(sprintf("Successfully fitted %d models\n", length(models)))
  return(models)
}

# =============================================================================
# Model Diagnostics and Summary Functions
# =============================================================================

#' Extract model summaries
extract_model_summary <- function(model) {
  if (is.null(model)) return(NULL)
  
  # Get basic model info
  community_metric <- attr(model, "community_metric")
  acoustic_indices <- attr(model, "acoustic_indices")
  
  # Extract fixed effects
  fixed_effects <- tidy(model, effects = "fixed") %>%
    filter(term != "(Intercept)") %>%
    select(acoustic_index = term, estimate, std.error, statistic, p.value) %>%
    mutate(
      community_metric = community_metric,
      significant = p.value < 0.05
    )
  
  # Extract random effects variances
  random_effects <- tidy(model, effects = "ran_pars") %>%
    select(group, estimate) %>%
    mutate(community_metric = community_metric)
  
  # Model fit statistics
  model_fit <- tibble(
    community_metric = community_metric,
    AIC = AIC(model),
    BIC = BIC(model),
    logLik = logLik(model)[1],
    n_obs = attr(model, "n_obs"),
    n_stations = attr(model, "n_stations"),
    r2_marginal = r2(model)$R2_marginal,  # Fixed effects only
    r2_conditional = r2(model)$R2_conditional  # Fixed + Random effects
  )
  
  return(list(
    fixed_effects = fixed_effects,
    random_effects = random_effects,
    model_fit = model_fit
  ))
}

#' Create comprehensive results summary
summarize_all_models <- function(models) {
  # Extract summaries
  summaries <- map(models, extract_model_summary)
  summaries <- compact(summaries)
  
  # Combine into data frames
  fixed_effects_all <- map_dfr(summaries, "fixed_effects")
  random_effects_all <- map_dfr(summaries, "random_effects")
  model_fit_all <- map_dfr(summaries, "model_fit")
  
  return(list(
    fixed_effects = fixed_effects_all,
    random_effects = random_effects_all,
    model_fit = model_fit_all,
    models = models
  ))
}

# =============================================================================
# Visualization Functions
# =============================================================================

#' Plot fixed effects (acoustic indices) across community metrics
plot_fixed_effects <- function(results) {
  p <- results$fixed_effects %>%
    mutate(
      acoustic_index = fct_reorder(acoustic_index, abs(estimate)),
      significant = ifelse(significant, "Significant (p < 0.05)", "Not significant")
    ) %>%
    ggplot(aes(x = estimate, y = acoustic_index, color = significant)) +
    geom_vline(xintercept = 0, linetype = "dashed", alpha = 0.5) +
    geom_errorbarh(aes(xmin = estimate - 1.96*std.error, 
                       xmax = estimate + 1.96*std.error), 
                   height = 0.2, alpha = 0.7) +
    geom_point(size = 3) +
    facet_wrap(~community_metric, scales = "free_x") +
    scale_color_manual(values = c("Significant (p < 0.05)" = "#e31a1c", 
                                  "Not significant" = "#969696")) +
    labs(
      title = "Fixed Effects: Acoustic Index Effects on Community Metrics",
      subtitle = "Error bars show 95% confidence intervals",
      x = "Effect Size (Estimate ± 95% CI)",
      y = "Acoustic Index",
      color = "Significance"
    ) +
    theme_minimal() +
    theme(
      legend.position = "bottom",
      strip.text = element_text(size = 10, face = "bold")
    )
  
  return(p)
}

#' Plot model fit comparison across community metrics
plot_model_fit <- function(results) {
  p1 <- results$model_fit %>%
    select(community_metric, r2_marginal, r2_conditional) %>%
    pivot_longer(cols = c(r2_marginal, r2_conditional), 
                 names_to = "r2_type", values_to = "r2_value") %>%
    mutate(
      r2_type = case_when(
        r2_type == "r2_marginal" ~ "Fixed Effects Only",
        r2_type == "r2_conditional" ~ "Fixed + Random Effects"
      )
    ) %>%
    ggplot(aes(x = fct_reorder(community_metric, r2_conditional), 
               y = r2_value, fill = r2_type)) +
    geom_col(position = "dodge", alpha = 0.8) +
    scale_fill_viridis_d(begin = 0.3, end = 0.8) +
    labs(
      title = "Model Fit: Variance Explained (R²)",
      subtitle = "Higher values indicate better predictive performance",
      x = "Community Metric",
      y = "R² (Proportion of Variance Explained)",
      fill = "Model Component"
    ) +
    coord_flip() +
    theme_minimal() +
    theme(legend.position = "bottom")
  
  return(p1)
}

#' Create correlation matrix of acoustic indices
plot_acoustic_correlation <- function(data) {
  # Select acoustic indices
  acoustic_cols <- data %>%
    select(matches("^(ACI|ADI|AEI|AR|BIO|H|NDSI|NP)$")) %>%
    select_if(is.numeric)
  
  if (ncol(acoustic_cols) < 2) {
    cat("Not enough acoustic indices for correlation plot\n")
    return(NULL)
  }
  
  # Calculate correlations
  cor_matrix <- cor(acoustic_cols, use = "complete.obs")
  
  # Create plot
  corrplot(cor_matrix, 
           method = "color",
           type = "upper",
           order = "hclust",
           tl.cex = 0.8,
           tl.col = "black",
           addCoef.col = "white",
           number.cex = 0.7,
           title = "Acoustic Indices Correlation Matrix",
           mar = c(0,0,2,0))
  
  return(cor_matrix)
}

# =============================================================================
# Main Analysis Pipeline
# =============================================================================

main_analysis <- function() {
  cat("=== Starting GLMM Analysis ===\n\n")
  
  # Step 1: Prepare data
  cat("Step 1: Data preparation\n")
  analysis_data <- prepare_analysis_dataset(acoustic_indices, community_metrics, env_data)
  
  # Step 2: Fit models
  cat("\nStep 2: Fitting GLMMs\n")
  models <- fit_all_community_models(analysis_data)
  
  if (length(models) == 0) {
    stop("No models were successfully fitted. Check your data and variable names.")
  }
  
  # Step 3: Summarize results
  cat("\nStep 3: Extracting results\n")
  results <- summarize_all_models(models)
  
  # Step 4: Create visualizations
  cat("\nStep 4: Creating visualizations\n")
  
  # Fixed effects plot
  p_fixed <- plot_fixed_effects(results)
  ggsave(file.path(plots_dir, "fixed_effects_summary.png"), 
         p_fixed, width = 12, height = 8, dpi = 300)
  
  # Model fit plot
  p_fit <- plot_model_fit(results)
  ggsave(file.path(plots_dir, "model_fit_comparison.png"), 
         p_fit, width = 10, height = 6, dpi = 300)
  
  # Correlation matrix
  png(file.path(plots_dir, "acoustic_indices_correlation.png"), 
      width = 8, height = 8, units = "in", res = 300)
  cor_matrix <- plot_acoustic_correlation(analysis_data)
  dev.off()
  
  # Step 5: Save results
  cat("\nStep 5: Saving results\n")
  
  # Save model objects
  saveRDS(models, file.path(output_dir, "glmm_models.rds"))
  
  # Save summary tables
  write_csv(results$fixed_effects, file.path(tables_dir, "fixed_effects_summary.csv"))
  write_csv(results$model_fit, file.path(tables_dir, "model_fit_summary.csv"))
  write_csv(results$random_effects, file.path(tables_dir, "random_effects_summary.csv"))
  
  # Save analysis dataset
  saveRDS(analysis_data, file.path(output_dir, "analysis_dataset.rds"))
  
  cat("\n=== Analysis Complete ===\n")
  cat(sprintf("Results saved to: %s\n", output_dir))
  cat(sprintf("Plots saved to: %s\n", plots_dir))
  cat(sprintf("Tables saved to: %s\n", tables_dir))
  
  return(results)
}

# =============================================================================
# Additional Analysis Functions
# =============================================================================

#' Identify best performing acoustic indices
identify_best_indices <- function(results) {
  best_indices <- results$fixed_effects %>%
    filter(significant) %>%
    group_by(acoustic_index) %>%
    summarise(
      n_significant = n(),
      mean_effect_size = mean(abs(estimate)),
      .groups = "drop"
    ) %>%
    arrange(desc(n_significant), desc(mean_effect_size))
  
  cat("Best performing acoustic indices (by frequency of significance):\n")
  print(best_indices)
  
  return(best_indices)
}

#' Create detailed model diagnostics
create_model_diagnostics <- function(models) {
  # This function would create residual plots, QQ plots, etc.
  # for each model - implement based on your specific needs
  
  diagnostics_plots <- map(names(models), function(metric_name) {
    model <- models[[metric_name]]
    if (is.null(model)) return(NULL)
    
    # Create diagnostic plots using performance package
    check_model(model)
  })
  
  names(diagnostics_plots) <- names(models)
  return(diagnostics_plots)
}

# =============================================================================
# Execute Analysis (uncomment to run)
# =============================================================================

# Uncomment the line below to run the full analysis
# results <- main_analysis()

# =============================================================================
# Session Info for Reproducibility
# =============================================================================

cat("=== Session Info ===\n")
sessionInfo()
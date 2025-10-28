#!/usr/bin/env Rscript

# Script 4: QUIET GLMM Analysis - Acoustic Indices vs Fish Community Patterns
# =============================================================================
# QUIET VERSION - Minimal console output to avoid context window overflow
# All outputs saved to files for inspection
# =============================================================================

# Suppress all package loading messages and warnings
suppressPackageStartupMessages({
  suppressWarnings({
    library(tidyverse)
    library(lme4) 
    library(lmerTest)
    library(broom.mixed)
    library(performance)
    library(ggeffects)
    library(here)
  })
})

# Set up project root path (assume running from project root)
project_root <- getwd()
cat("Project root detected:", project_root, "\n")
log_file <- file.path(project_root, "data", "processed", "glmm_analysis_log.txt")
sink(log_file, append = FALSE, type = "output")

cat("=== GLMM ANALYSIS LOG ===\n")
cat("Started at:", as.character(Sys.time()), "\n\n")

# Set up output directories (all in data/processed/)
output_dir <- file.path(project_root, "data", "processed", "04_glmm_results")
plots_dir <- file.path(output_dir, "plots") 
tables_dir <- file.path(output_dir, "tables")
models_dir <- file.path(output_dir, "models")

dir.create(output_dir, recursive = TRUE, showWarnings = FALSE)
dir.create(plots_dir, recursive = TRUE, showWarnings = FALSE)  
dir.create(tables_dir, recursive = TRUE, showWarnings = FALSE)
dir.create(models_dir, recursive = TRUE, showWarnings = FALSE)

cat("Output directories created in:", output_dir, "\n")

# Load data (CSV files from Python pipeline)
tryCatch({
  acoustic_indices <- read_csv(file.path(project_root, "data", "processed", "02_acoustic_indices", "acoustic_indices_combined.csv"), show_col_types = FALSE)
  community_metrics <- read_csv(file.path(project_root, "data", "processed", "03_community_metrics", "community_metrics_combined.csv"), show_col_types = FALSE)
  env_data <- read_csv(file.path(project_root, "data", "processed", "environmental_data.csv"), show_col_types = FALSE)
  
  cat("Data loaded successfully:\n")
  cat("- Acoustic indices:", nrow(acoustic_indices), "records\n")
  cat("- Community metrics:", nrow(community_metrics), "records\n") 
  cat("- Environmental data:", nrow(env_data), "records\n")
  
}, error = function(e) {
  cat("ERROR loading data:", e$message, "\n")
  sink()  # Close log file
  stop("Data loading failed. Check that previous scripts have run successfully.")
})

# Merge datasets and convert types
merged_data <- acoustic_indices %>%
  # Convert datetime from character to POSIXct
  mutate(datetime = as.POSIXct(datetime)) %>%
  left_join(
    community_metrics %>% mutate(datetime = as.POSIXct(datetime)), 
    by = c("station", "datetime")
  ) %>%
  left_join(
    env_data %>% mutate(datetime = as.POSIXct(datetime)), 
    by = c("station", "datetime")
  ) %>%
  mutate(
    month = factor(month(datetime)),
    hour = factor(hour(datetime)),
    station = factor(station)
  )

# Create environmental bins
if ("temperature" %in% names(merged_data)) {
  merged_data <- merged_data %>%
    mutate(temp_bin = cut(temperature, breaks = 5, labels = paste0("T", 1:5)))
}

if ("depth" %in% names(merged_data)) {
  merged_data <- merged_data %>%
    mutate(depth_bin = cut(depth, breaks = 5, labels = paste0("D", 1:5)))
}

cat("Data merged successfully:", nrow(merged_data), "final records\n")

# QUIET GLMM function
fit_glmm_quiet <- function(data, outcome_var) {
  
  # Use available acoustic predictors
  acoustic_predictors <- c("ADI", "SNRt", "nROI", "ACTtFraction", "ZCR", "SKEWt")
  available_predictors <- intersect(acoustic_predictors, names(data))
  
  if (length(available_predictors) == 0) {
    cat("No predictors available for", outcome_var, "\n")
    return(NULL)
  }
  
  # Build formula
  fixed_effects <- paste(available_predictors, collapse = " + ")
  random_effects <- "(1|station) + (1|month) + (1|hour)"
  
  if ("temp_bin" %in% names(data)) {
    random_effects <- paste(random_effects, "+ (1|temp_bin)")
  }
  if ("depth_bin" %in% names(data)) {
    random_effects <- paste(random_effects, "+ (1|depth_bin)")
  }
  
  formula_str <- paste(outcome_var, "~", fixed_effects, "+", random_effects)
  
  cat("Fitting", outcome_var, "with", length(available_predictors), "predictors\n")
  
  # Fit model with minimal output
  model <- tryCatch({
    suppressWarnings(suppressMessages(
      lmer(as.formula(formula_str), data = data, REML = TRUE,
           control = lmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5)))
    ))
  }, error = function(e) {
    cat("Model failed for", outcome_var, "- trying simplified version\n")
    simple_formula <- paste(outcome_var, "~", fixed_effects, "+ (1|station) + (1|month)")
    tryCatch({
      suppressWarnings(suppressMessages(
        lmer(as.formula(simple_formula), data = data, REML = TRUE)
      ))
    }, error = function(e2) {
      cat("Simplified model also failed for", outcome_var, "\n")
      return(NULL)
    })
  })
  
  if (!is.null(model)) {
    # Store metadata
    attr(model, "outcome_variable") <- outcome_var
    attr(model, "formula_string") <- formula_str
    attr(model, "n_observations") <- nrow(model@frame)
    cat("✓ Model fitted for", outcome_var, ":", attr(model, "n_observations"), "observations\n")
  }
  
  return(model)
}

# Fit all models
community_outcomes <- c("species_richness", "abundance", "diversity_index", "calling_activity", "dominant_species_prop")
available_outcomes <- intersect(community_outcomes, names(merged_data))

cat("\nFitting", length(available_outcomes), "models:\n")
for (outcome in available_outcomes) {
  cat("-", outcome, "\n")
}
cat("\n")

models <- map(available_outcomes, ~fit_glmm_quiet(merged_data, .x))
names(models) <- available_outcomes
models <- compact(models)  # Remove failed models

cat("Successfully fitted", length(models), "out of", length(available_outcomes), "models\n\n")

if (length(models) > 0) {
  
  # Extract results tables
  all_fixed_effects <- map_dfr(names(models), function(model_name) {
    model <- models[[model_name]]
    suppressWarnings(suppressMessages(
      tidy(model, effects = "fixed") %>%
        mutate(outcome_variable = model_name) %>%
        select(outcome_variable, everything())
    ))
  })
  
  all_random_effects <- map_dfr(names(models), function(model_name) {
    model <- models[[model_name]]
    suppressWarnings(suppressMessages(
      tidy(model, effects = "ran_pars") %>%
        mutate(outcome_variable = model_name) %>%
        select(outcome_variable, everything())
    ))
  })
  
  # Model fit statistics
  model_fit_stats <- map_dfr(names(models), function(model_name) {
    model <- models[[model_name]]
    r2_vals <- suppressWarnings(suppressMessages(performance::r2(model)))
    
    tibble(
      outcome_variable = model_name,
      n_observations = attr(model, "n_observations"),
      AIC = AIC(model),
      BIC = BIC(model), 
      logLik = as.numeric(logLik(model)),
      r2_marginal = r2_vals$R2_marginal,
      r2_conditional = r2_vals$R2_conditional
    )
  })
  
  # Find significant relationships
  significant_relationships <- all_fixed_effects %>%
    filter(p.value < 0.05, term != "(Intercept)")
  
  # Save all results
  write_csv(all_fixed_effects, file.path(tables_dir, "fixed_effects_results.csv"))
  write_csv(all_random_effects, file.path(tables_dir, "random_effects_results.csv"))
  write_csv(model_fit_stats, file.path(tables_dir, "model_fit_statistics.csv"))
  saveRDS(models, file.path(models_dir, "glmm_models.rds"))
  
  # Create effect plots for top 3 significant relationships
  if (nrow(significant_relationships) > 0) {
    cat("Creating effect plots for significant relationships...\n")
    
    top_relationships <- significant_relationships %>%
      arrange(p.value) %>%
      slice_head(n = 3)
    
    for (i in 1:nrow(top_relationships)) {
      rel <- top_relationships[i, ]
      model <- models[[rel$outcome_variable]]
      
      tryCatch({
        effect_plot <- suppressWarnings(suppressMessages(
          plot(ggeffects::ggpredict(model, terms = rel$term))
        ))
        effect_plot <- effect_plot + 
          labs(title = paste("Effect of", rel$term, "on", rel$outcome_variable),
               subtitle = paste("β =", round(rel$estimate, 3), ", p =", round(rel$p.value, 3))) +
          theme_minimal()
        
        plot_filename <- file.path(plots_dir, paste0("effect_", rel$outcome_variable, "_", rel$term, ".png"))
        suppressMessages(ggsave(plot_filename, effect_plot, width = 8, height = 6, dpi = 300))
        
        cat("✓ Saved plot:", basename(plot_filename), "\n")
      }, error = function(e) {
        cat("Could not create plot for", rel$term, "on", rel$outcome_variable, "\n")
      })
    }
  }
  
  # Summary
  cat("\n=== ANALYSIS SUMMARY ===\n")
  cat("Models fitted:", length(models), "\n")
  cat("Total observations:", max(model_fit_stats$n_observations), "\n")
  cat("Stations:", length(unique(merged_data$station)), "\n")
  cat("Significant relationships (p < 0.05):", nrow(significant_relationships), "\n")
  
  if (nrow(significant_relationships) > 0) {
    cat("\nSIGNIFICANT FINDINGS:\n")
    for (i in 1:min(5, nrow(significant_relationships))) {
      rel <- significant_relationships[i, ]
      cat(sprintf("- %s → %s (β=%.3f, p=%.3f)\n",
                 rel$term, rel$outcome_variable, rel$estimate, rel$p.value))
    }
  } else {
    cat("\nNo significant acoustic predictors found at p < 0.05 level\n")
  }
  
  cat("\nOutput files saved to:", output_dir, "\n")
  cat("- Model objects: models/glmm_models.rds\n")
  cat("- Results tables: tables/\n")
  cat("- Effect plots: plots/\n")
  
} else {
  cat("No models fitted successfully\n")
  cat("Available variables:", paste(names(merged_data), collapse = ", "), "\n")
}

cat("\nCompleted at:", as.character(Sys.time()), "\n")

# Close log file and return output to console
sink()

# Print final summary to console (this is all the user will see)
cat("🔬 GLMM Analysis Complete!\n")
cat("📁 Results saved to: data/processed/04_glmm_results/\n")
cat("📋 Log file: data/processed/glmm_analysis_log.txt\n")

if (exists("models") && length(models) > 0) {
  cat("✅ Models fitted:", length(models), "\n")
  if (exists("significant_relationships") && nrow(significant_relationships) > 0) {
    cat("🎯 Significant relationships found:", nrow(significant_relationships), "\n")
    cat("📊 Top finding:", significant_relationships$term[1], "→", 
        significant_relationships$outcome_variable[1], 
        "(p =", round(significant_relationships$p.value[1], 3), ")\n")
  } else {
    cat("📊 No significant relationships found (p < 0.05)\n")
  }
} else {
  cat("❌ No models could be fitted - check log file for details\n")
}

cat("📈 View results: ls data/processed/04_glmm_results/\n")
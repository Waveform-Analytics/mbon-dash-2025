
# Updated GLMM Script with Correct Variable Names
# Generated automatically from Python pipeline outputs

library(tidyverse)
library(lme4)
library(lmerTest) 
library(broom.mixed)
library(performance)
library(ggeffects)
library(here)

# Load data (now in correct format)
cat("Loading prepared data...\n")
acoustic_indices <- readRDS(here("outputs", "02_acoustic_indices", "acoustic_indices_combined.rds"))
community_metrics <- readRDS(here("outputs", "03_community_metrics", "community_metrics_combined.rds"))
env_data <- readRDS(here("data", "processed", "environmental_data.rds"))

# Available variables in your dataset:
# Community metrics: species_richness, abundance, diversity_index, calling_activity, dominant_species_prop, fish_species_richness_binary, dolphin_activity, any_fish_activity, multi_fish_species, evenness
# Acoustic indices: ADI, SNRt, nROI, ACTtFraction, ZCR, SKEWt, EVNtMean, MEANt, ACTspFract, EPS_KURT, ECU, NBPEAKS, TFSD, BGNt, BioEnergy, VARf, VARt, BIO

# Merge datasets
merged_data <- acoustic_indices %>%
  left_join(community_metrics, by = c("station", "datetime")) %>%
  left_join(env_data, by = c("station", "datetime")) %>%
  mutate(
    month = factor(month(datetime)),
    hour = factor(hour(datetime)),
    station = factor(station)
  )

# Create environmental bins if temperature and depth available
if ("temperature" %in% names(merged_data)) {
  merged_data <- merged_data %>%
    mutate(temp_bin = cut(temperature, breaks = 5, labels = paste0("T", 1:5)))
}

if ("depth" %in% names(merged_data)) {
  merged_data <- merged_data %>%
    mutate(depth_bin = cut(depth, breaks = 5, labels = paste0("D", 1:5)))
}

# Function to fit GLMM for a community metric
fit_glmm <- function(data, outcome_var, acoustic_predictors = NULL) {
  
  if (is.null(acoustic_predictors)) {
    # Use available acoustic indices
    acoustic_predictors <- c("ADI", "SNRt", "nROI", "ACTtFraction", "ZCR", "SKEWt")
  }
  
  # Filter to available predictors
  available_predictors <- intersect(acoustic_predictors, names(data))
  
  if (length(available_predictors) == 0) {
    stop("No acoustic predictors available")
  }
  
  # Create formula
  fixed_effects <- paste(available_predictors, collapse = " + ")
  random_effects <- "(1|station) + (1|month) + (1|hour)"
  
  # Add environmental random effects if available
  if ("temp_bin" %in% names(data)) {
    random_effects <- paste(random_effects, "+ (1|temp_bin)")
  }
  if ("depth_bin" %in% names(data)) {
    random_effects <- paste(random_effects, "+ (1|depth_bin)")
  }
  
  formula_str <- paste(outcome_var, "~", fixed_effects, "+", random_effects)
  model_formula <- as.formula(formula_str)
  
  cat("Fitting:", formula_str, "\n")
  
  # Fit model
  tryCatch({
    lmer(model_formula, data = data, REML = TRUE)
  }, error = function(e) {
    cat("Error fitting model for", outcome_var, ":", e$message, "\n")
    return(NULL)
  })
}

# Fit models for available community metrics
community_outcomes <- c("species_richness", "abundance", "diversity_index", "calling_activity", "dominant_species_prop")

# Filter to available outcomes
available_outcomes <- intersect(community_outcomes, names(merged_data))

cat("Fitting models for:", paste(available_outcomes, collapse = ", "), "\n")

# Fit all models
models <- map(available_outcomes, ~fit_glmm(merged_data, .x))
names(models) <- available_outcomes

# Remove failed models
models <- compact(models)

cat("Successfully fitted", length(models), "models\n")

# Print model summaries
for (i in seq_along(models)) {
  cat("\n", "="*50, "\n")
  cat("Model for:", names(models)[i], "\n")
  cat("="*50, "\n")
  print(summary(models[[i]]))
}

# Model diagnostics and effects plots
if (length(models) > 0) {
  cat("\nModels fitted successfully!\n")
  cat("Available for analysis:", paste(names(models), collapse = ", "), "\n")
  
  # You can now run additional analyses:
  # - plot(ggeffects::ggpredict(models[[1]]))  # Effect plots
  # - performance::r2(models[[1]])             # R-squared
  # - performance::check_model(models[[1]])    # Diagnostics
} else {
  cat("No models fitted successfully. Check your data and variable names.\n")
}

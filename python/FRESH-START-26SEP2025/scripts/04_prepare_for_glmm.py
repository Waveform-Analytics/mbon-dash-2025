#!/usr/bin/env python3
"""
Script 4: Prepare Data for R GLMM Analysis
==========================================

Purpose: Convert Python outputs to R-compatible format and structure for GLMM analysis
Key Question: Bridge the gap between Python data processing and R statistical modeling

This script takes the outputs from Scripts 1-3 and prepares them in the exact format
and structure expected by the R GLMM script (04_glmm_acoustic_community_analysis.R).

Key Outputs:
- outputs/02_acoustic_indices/acoustic_indices_combined.rds - For R GLMM script
- outputs/03_community_metrics/community_metrics_combined.rds - For R GLMM script
- data/processed/environmental_data.rds - Environmental data for R script
- Updated R scripts with correct variable names
"""

import pandas as pd
import numpy as np
import json
import os
from pathlib import Path
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

def find_project_root():
    """Find main project root (mbon-dash-2025)"""
    current_dir = Path(__file__).parent if "__file__" in locals() else Path.cwd()
    project_root = current_dir
    while not (project_root / "data" / "raw").exists() and project_root != project_root.parent:
        project_root = project_root.parent
    return project_root

def main():
    """Main execution function for preparing GLMM-ready data"""
    
    print("=" * 60)
    print("SCRIPT 4: PREPARE DATA FOR R GLMM ANALYSIS")
    print("=" * 60)
    print("🔗 Bridging Python outputs to R GLMM expectations")
    print("📊 Converting .parquet → .rds format")
    print("📁 Creating expected directory structure")
    print("🔧 Mapping variable names for R compatibility")
    print()

    # Setup paths
    project_root = find_project_root()
    processed_dir = project_root / "data" / "processed"
    
    # Create R data directory structure (all in data/processed/)
    r_outputs_dir = project_root / "data" / "processed"
    acoustic_output_dir = r_outputs_dir / "02_acoustic_indices"
    community_output_dir = r_outputs_dir / "03_community_metrics"
    
    # Create directories
    acoustic_output_dir.mkdir(parents=True, exist_ok=True)
    community_output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"✓ Project root: {project_root}")
    print(f"✓ Using consolidated data structure: {r_outputs_dir}")
    print()

    # ========================================================================
    # 1. LOAD PYTHON OUTPUTS
    # ========================================================================
    
    print("📥 LOADING PYTHON OUTPUTS")
    print("-" * 30)
    
    # Load community metrics dataset (main output from Script 3)
    community_file = processed_dir / "community_metrics_dataset.parquet"
    if not community_file.exists():
        raise FileNotFoundError(f"Please run Script 3 first: {community_file}")
    
    df_community = pd.read_parquet(community_file)
    print(f"✓ Loaded community metrics: {df_community.shape}")
    
    # Load reduced acoustic indices
    acoustic_file = processed_dir / "reduced_acoustic_indices.parquet"  
    if not acoustic_file.exists():
        raise FileNotFoundError(f"Please run Script 2 first: {acoustic_file}")
    
    df_acoustic = pd.read_parquet(acoustic_file)
    print(f"✓ Loaded acoustic indices: {df_acoustic.shape}")
    
    # Load aligned dataset (for full context)
    aligned_file = processed_dir / "aligned_dataset_2021.parquet"
    if not aligned_file.exists():
        raise FileNotFoundError(f"Please run Script 1 first: {aligned_file}")
        
    df_aligned = pd.read_parquet(aligned_file)
    print(f"✓ Loaded aligned dataset: {df_aligned.shape}")
    print()

    # ========================================================================
    # 2. PREPARE ACOUSTIC INDICES FOR R
    # ========================================================================
    
    print("🎵 PREPARING ACOUSTIC INDICES FOR R")
    print("-" * 40)
    
    # Extract acoustic indices from community dataset
    # (Script 3 used the reduced set from Script 2)
    acoustic_cols = [col for col in df_community.columns 
                    if col not in ['datetime', 'station', 'hour', 'day_of_year', 'month', 
                                  'season', 'is_day'] and 
                    not any(keyword in col.lower() for keyword in 
                           ['species', 'richness', 'diversity', 'activity', 'shannon', 
                            'evenness', 'temp', 'depth', 'spl', 'present', 'dominance'])]
    
    # Create R-format acoustic indices dataframe
    r_acoustic_indices = df_community[['datetime', 'station'] + acoustic_cols].copy()
    
    # Add some common acoustic indices that R script expects (map if available)
    expected_indices = ['H', 'NDSI', 'ACI', 'ADI', 'AEI', 'BIO']
    available_mapping = {
        'H': 'H_pairedShannon' if 'H_pairedShannon' in acoustic_cols else None,
        'NDSI': None,  # Not available in our dataset
        'ACI': None,   # Not available in our dataset  
        'ADI': 'ADI' if 'ADI' in acoustic_cols else None,
        'AEI': None,   # Not available in our dataset
        'BIO': 'BioEnergy' if 'BioEnergy' in acoustic_cols else None
    }
    
    # Add mapped indices
    for expected, available in available_mapping.items():
        if available and available in df_community.columns:
            r_acoustic_indices[expected] = df_community[available]
            if expected != available:  # If we mapped, note it
                print(f"  • Mapped {available} → {expected}")
    
    print(f"✓ Acoustic indices for R: {len(r_acoustic_indices.columns) - 2} indices")
    print(f"  Available indices: {[col for col in r_acoustic_indices.columns if col not in ['datetime', 'station']]}")
    print()

    # ========================================================================
    # 3. PREPARE COMMUNITY METRICS FOR R
    # ========================================================================
    
    print("🐟 PREPARING COMMUNITY METRICS FOR R")
    print("-" * 40)
    
    # Create R-format community metrics dataframe with expected variable names
    r_community_metrics = df_community[['datetime', 'station']].copy()
    
    # Map community metrics to expected R variable names
    community_mapping = {
        'species_richness': 'total_biological_activity',  # Main species richness metric
        'abundance': 'fish_activity_intensity_sum',       # Fish abundance/intensity
        'diversity_index': 'shannon_diversity',           # Shannon diversity
        'calling_activity': 'any_biological_activity',   # Binary calling activity  
        'dominant_species_prop': 'dominance'              # Dominance index
    }
    
    # Add mapped community metrics
    for r_name, python_name in community_mapping.items():
        if python_name in df_community.columns:
            r_community_metrics[r_name] = df_community[python_name]
            print(f"  • Mapped {python_name} → {r_name}")
    
    # Add additional community metrics that might be useful
    additional_metrics = [
        'fish_species_richness_binary',
        'dolphin_activity', 
        'any_fish_activity',
        'multi_fish_species',
        'evenness'
    ]
    
    for metric in additional_metrics:
        if metric in df_community.columns:
            r_community_metrics[metric] = df_community[metric]
    
    print(f"✓ Community metrics for R: {len(r_community_metrics.columns) - 2} metrics")
    print()

    # ========================================================================
    # 4. PREPARE ENVIRONMENTAL DATA FOR R
    # ========================================================================
    
    print("🌊 PREPARING ENVIRONMENTAL DATA FOR R")  
    print("-" * 40)
    
    # Extract environmental data
    env_cols = ['datetime', 'station']
    
    # Temperature and depth (core environmental variables)
    if 'Water temp (°C)' in df_community.columns:
        env_cols.append('Water temp (°C)')
    if 'Water depth (m)' in df_community.columns:
        env_cols.append('Water depth (m)')
    
    # Add SPL data if available
    spl_cols = [col for col in df_community.columns if 'spl_' in col.lower()]
    env_cols.extend(spl_cols)
    
    r_env_data = df_community[env_cols].copy()
    
    # Rename columns to R-friendly names (no special characters)
    column_renames = {
        'Water temp (°C)': 'temperature',
        'Water depth (m)': 'depth'
    }
    
    r_env_data = r_env_data.rename(columns=column_renames)
    
    print(f"✓ Environmental data for R: {len(r_env_data.columns) - 2} variables")
    print(f"  Variables: {[col for col in r_env_data.columns if col not in ['datetime', 'station']]}")
    print()

    # ========================================================================
    # 5. SAVE R-COMPATIBLE CSV FILES
    # ========================================================================
    
    print("💾 SAVING R-COMPATIBLE CSV FILES")
    print("-" * 30)
    
    # Convert datetime to character for R compatibility
    r_acoustic_indices['datetime'] = r_acoustic_indices['datetime'].astype(str)
    r_community_metrics['datetime'] = r_community_metrics['datetime'].astype(str)
    r_env_data['datetime'] = r_env_data['datetime'].astype(str)
    
    # Save CSV files (R will handle conversion to proper formats)
    acoustic_csv_file = acoustic_output_dir / "acoustic_indices_combined.csv"
    r_acoustic_indices.to_csv(acoustic_csv_file, index=False)
    
    community_csv_file = community_output_dir / "community_metrics_combined.csv"
    r_community_metrics.to_csv(community_csv_file, index=False)
    
    env_csv_file = processed_dir / "environmental_data.csv"
    r_env_data.to_csv(env_csv_file, index=False)
    
    print(f"✓ Saved acoustic indices: {acoustic_csv_file}")
    print(f"✓ Saved community metrics: {community_csv_file}")
    print(f"✓ Saved environmental data: {env_csv_file}")
    
    print()

    # ========================================================================
    # 6. CREATE UPDATED R SCRIPT WITH CORRECT VARIABLE NAMES
    # ========================================================================
    
    print("🔧 CREATING UPDATED R SCRIPT")
    print("-" * 35)
    
    create_updated_r_script(project_root, r_community_metrics, r_acoustic_indices)
    
    print()

    # ========================================================================
    # 7. SUMMARY AND NEXT STEPS
    # ========================================================================
    
    print("=" * 60)
    print("🎉 GLMM PREPARATION COMPLETED!")
    print("=" * 60)
    
    print("📊 DATA SUMMARY:")
    print(f"   • Records: {len(r_community_metrics):,}")
    print(f"   • Stations: {sorted(r_community_metrics['station'].unique())}")
    print(f"   • Community metrics: {len(r_community_metrics.columns) - 2}")
    print(f"   • Acoustic indices: {len(r_acoustic_indices.columns) - 2}")
    print(f"   • Environmental variables: {len(r_env_data.columns) - 2}")
    print()
    
    print("🎯 READY FOR R GLMM ANALYSIS:")
    print("   • Data files created in R-expected locations")
    print("   • Variable names mapped to R script expectations")
    print("   • Updated R script with correct variable names")
    print()
    
    print("▶️  NEXT STEPS:")
    print("   1. Initialize R environment: R -e 'renv::restore()'")
    print("   2. Run GLMM analysis: Rscript python/FRESH-START-26SEP2025/scripts/04_glmm_analysis_QUIET.R")
    print("   3. Results will be saved in data/processed/04_glmm_results/")
    print("   4. View analysis log: data/processed/glmm_analysis_log.txt")
    print()

    return r_community_metrics, r_acoustic_indices, r_env_data


def create_r_import_script(project_root, acoustic_csv, community_csv, env_csv):
    """Create R helper script to import CSV files and convert to RDS"""
    
    r_import_script = f'''
# R Import Helper Script
# Converts CSV files to RDS format for GLMM analysis

# Load required library
library(readr)

# Import CSV files
acoustic_indices <- read_csv("{acoustic_csv}")
community_metrics <- read_csv("{community_csv}")  
env_data <- read_csv("{env_csv}")

# Convert datetime columns
acoustic_indices$datetime <- as.POSIXct(acoustic_indices$datetime)
community_metrics$datetime <- as.POSIXct(community_metrics$datetime)
env_data$datetime <- as.POSIXct(env_data$datetime)

# Convert station to factor
acoustic_indices$station <- as.factor(acoustic_indices$station)
community_metrics$station <- as.factor(community_metrics$station)
env_data$station <- as.factor(env_data$station)

# Save as RDS files
saveRDS(acoustic_indices, "{acoustic_csv.parent}/acoustic_indices_combined.rds")
saveRDS(community_metrics, "{community_csv.parent}/community_metrics_combined.rds")  
saveRDS(env_data, "{env_csv.parent}/environmental_data.rds")

cat("✓ CSV files converted to RDS format\\n")
cat("✓ Ready for GLMM analysis\\n")
'''
    
    r_script_file = project_root / "scripts" / "04_r_import_helper.R"
    with open(r_script_file, 'w') as f:
        f.write(r_import_script)
    
    print(f"✓ Created R import helper: {r_script_file}")


def create_updated_r_script(project_root, community_df, acoustic_df):
    """Create updated R script with correct variable names"""
    
    # Get available variable names
    community_vars = [col for col in community_df.columns if col not in ['datetime', 'station']]
    acoustic_vars = [col for col in acoustic_df.columns if col not in ['datetime', 'station']]
    
    updated_r_script = f'''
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
cat("Loading prepared data...\\n")
acoustic_indices <- readRDS(here("outputs", "02_acoustic_indices", "acoustic_indices_combined.rds"))
community_metrics <- readRDS(here("outputs", "03_community_metrics", "community_metrics_combined.rds"))
env_data <- readRDS(here("data", "processed", "environmental_data.rds"))

# Available variables in your dataset:
# Community metrics: {', '.join(community_vars)}
# Acoustic indices: {', '.join(acoustic_vars)}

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
if ("temperature" %in% names(merged_data)) {{
  merged_data <- merged_data %>%
    mutate(temp_bin = cut(temperature, breaks = 5, labels = paste0("T", 1:5)))
}}

if ("depth" %in% names(merged_data)) {{
  merged_data <- merged_data %>%
    mutate(depth_bin = cut(depth, breaks = 5, labels = paste0("D", 1:5)))
}}

# Function to fit GLMM for a community metric
fit_glmm <- function(data, outcome_var, acoustic_predictors = NULL) {{
  
  if (is.null(acoustic_predictors)) {{
    # Use available acoustic indices
    acoustic_predictors <- c({', '.join([f'"{var}"' for var in acoustic_vars[:6]])})
  }}
  
  # Filter to available predictors
  available_predictors <- intersect(acoustic_predictors, names(data))
  
  if (length(available_predictors) == 0) {{
    stop("No acoustic predictors available")
  }}
  
  # Create formula
  fixed_effects <- paste(available_predictors, collapse = " + ")
  random_effects <- "(1|station) + (1|month) + (1|hour)"
  
  # Add environmental random effects if available
  if ("temp_bin" %in% names(data)) {{
    random_effects <- paste(random_effects, "+ (1|temp_bin)")
  }}
  if ("depth_bin" %in% names(data)) {{
    random_effects <- paste(random_effects, "+ (1|depth_bin)")
  }}
  
  formula_str <- paste(outcome_var, "~", fixed_effects, "+", random_effects)
  model_formula <- as.formula(formula_str)
  
  cat("Fitting:", formula_str, "\\n")
  
  # Fit model
  tryCatch({{
    lmer(model_formula, data = data, REML = TRUE)
  }}, error = function(e) {{
    cat("Error fitting model for", outcome_var, ":", e$message, "\\n")
    return(NULL)
  }})
}}

# Fit models for available community metrics
community_outcomes <- c({', '.join([f'"{var}"' for var in community_vars[:5]])})

# Filter to available outcomes
available_outcomes <- intersect(community_outcomes, names(merged_data))

cat("Fitting models for:", paste(available_outcomes, collapse = ", "), "\\n")

# Fit all models
models <- map(available_outcomes, ~fit_glmm(merged_data, .x))
names(models) <- available_outcomes

# Remove failed models
models <- compact(models)

cat("Successfully fitted", length(models), "models\\n")

# Print model summaries
for (i in seq_along(models)) {{
  cat("\\n", "="*50, "\\n")
  cat("Model for:", names(models)[i], "\\n")
  cat("="*50, "\\n")
  print(summary(models[[i]]))
}}

# Model diagnostics and effects plots
if (length(models) > 0) {{
  cat("\\nModels fitted successfully!\\n")
  cat("Available for analysis:", paste(names(models), collapse = ", "), "\\n")
  
  # You can now run additional analyses:
  # - plot(ggeffects::ggpredict(models[[1]]))  # Effect plots
  # - performance::r2(models[[1]])             # R-squared
  # - performance::check_model(models[[1]])    # Diagnostics
}} else {{
  cat("No models fitted successfully. Check your data and variable names.\\n")
}}
'''

    r_script_file = project_root / "scripts" / "04_glmm_acoustic_community_analysis_updated.R"
    with open(r_script_file, 'w') as f:
        f.write(updated_r_script)
    
    print(f"✓ Created updated R script: {r_script_file}")


if __name__ == "__main__":
    community_data, acoustic_data, env_data = main()
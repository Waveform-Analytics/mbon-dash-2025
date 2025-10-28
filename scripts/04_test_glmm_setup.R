# Script 4 Test Runner: Interactive GLMM Setup and Testing
# Use this to test your data loading and adjust variable names before running the full analysis

# =============================================================================
# Load Required Libraries (install if needed)
# =============================================================================

required_packages <- c("tidyverse", "lme4", "lmerTest", "broom.mixed", 
                      "performance", "ggeffects", "corrplot", "viridis", "patchwork")

# Set CRAN mirror
options(repos = c(CRAN = "https://cran.rstudio.com/"))

# Check and install missing packages
new_packages <- required_packages[!(required_packages %in% installed.packages()[,"Package"])]
if(length(new_packages)) {
  cat("Installing missing packages:", paste(new_packages, collapse = ", "), "\n")
  install.packages(new_packages, dependencies = TRUE)
}

# Load libraries
lapply(required_packages, library, character.only = TRUE)

# =============================================================================
# Step 1: Test Data Loading
# =============================================================================

cat("=== Testing Data Loading ===\n")

# Test if your output files from previous scripts exist
acoustic_file <- here::here("outputs", "02_acoustic_indices", "acoustic_indices_combined.rds")
community_file <- here::here("outputs", "03_community_metrics", "community_metrics_combined.rds")

cat("Checking for required files:\n")
cat("Acoustic indices file:", ifelse(file.exists(acoustic_file), "✓ Found", "✗ Missing"), "\n")
cat("Community metrics file:", ifelse(file.exists(community_file), "✓ Found", "✗ Missing"), "\n")

if (!file.exists(acoustic_file) | !file.exists(community_file)) {
  cat("\n⚠️  Some required files are missing. You may need to:\n")
  cat("   1. Run Scripts 2 and 3 first, OR\n")
  cat("   2. Adjust the file paths below to match your actual data files\n\n")
}

# =============================================================================
# Step 2: Load and Examine Your Data
# =============================================================================

# Try to load your data (adjust paths as needed)
tryCatch({
  # Load acoustic indices
  if (file.exists(acoustic_file)) {
    acoustic_indices <- readRDS(acoustic_file)
    cat("✓ Loaded acoustic indices:", nrow(acoustic_indices), "rows\n")
    cat("  Columns:", paste(names(acoustic_indices), collapse = ", "), "\n\n")
  } else {
    cat("ℹ️  Loading from alternative location (adjust path as needed):\n")
    # acoustic_indices <- readRDS("path/to/your/acoustic/data.rds")
    cat("   Please specify the correct path to your acoustic indices data\n\n")
  }
  
  # Load community metrics  
  if (file.exists(community_file)) {
    community_metrics <- readRDS(community_file)
    cat("✓ Loaded community metrics:", nrow(community_metrics), "rows\n")
    cat("  Columns:", paste(names(community_metrics), collapse = ", "), "\n\n")
  } else {
    cat("ℹ️  Loading from alternative location (adjust path as needed):\n")
    # community_metrics <- readRDS("path/to/your/community/data.rds")  
    cat("   Please specify the correct path to your community metrics data\n\n")
  }
  
}, error = function(e) {
  cat("❌ Error loading data:", e$message, "\n")
  cat("   Please adjust the file paths in this script\n\n")
})

# =============================================================================
# Step 3: Examine Your Variable Names
# =============================================================================

cat("=== Examining Variable Names ===\n")

# Function to safely examine data structure
examine_data <- function(data, name) {
  if (exists(deparse(substitute(data))) && !is.null(data)) {
    cat("\n", name, ":\n")
    cat("  Dimensions:", nrow(data), "rows x", ncol(data), "columns\n")
    cat("  Key columns:\n")
    
    # Look for common patterns
    datetime_cols <- names(data)[grepl("time|date", names(data), ignore.case = TRUE)]
    station_cols <- names(data)[grepl("station|site|location", names(data), ignore.case = TRUE)]
    temp_cols <- names(data)[grepl("temp|temperature", names(data), ignore.case = TRUE)]
    depth_cols <- names(data)[grepl("depth", names(data), ignore.case = TRUE)]
    
    if (length(datetime_cols) > 0) cat("    Date/Time:", paste(datetime_cols, collapse = ", "), "\n")
    if (length(station_cols) > 0) cat("    Station/Site:", paste(station_cols, collapse = ", "), "\n")
    if (length(temp_cols) > 0) cat("    Temperature:", paste(temp_cols, collapse = ", "), "\n")
    if (length(depth_cols) > 0) cat("    Depth:", paste(depth_cols, collapse = ", "), "\n")
    
    # Show first few rows
    cat("  First few rows:\n")
    print(head(data, 3))
  } else {
    cat(name, ": Not loaded\n")
  }
}

# Examine your datasets
if (exists("acoustic_indices")) examine_data(acoustic_indices, "Acoustic Indices")
if (exists("community_metrics")) examine_data(community_metrics, "Community Metrics")

# =============================================================================
# Step 4: Identify Your Specific Variable Names
# =============================================================================

cat("\n=== Variable Name Configuration ===\n")
cat("Based on the data examination above, please update these variable names in the main script:\n\n")

# Template for you to fill in
cat("# In the main script (04_glmm_acoustic_community_analysis.R), update these:\n\n")

cat("# 1. Community metrics (line ~145):\n")
cat('community_metrics <- c("your_species_richness_column", \n')
cat('                      "your_abundance_column",\n') 
cat('                      "your_diversity_column",\n')
cat('                      "your_calling_activity_column")\n\n')

cat("# 2. Environmental data loading (line ~44):\n")
cat("# If temperature and depth are already in your acoustic_indices or community_metrics:\n")
cat('# Comment out the env_data loading line and modify prepare_analysis_dataset()\n\n')

cat("# 3. Column names in create_environmental_bins() function (lines ~55-56):\n")
cat("# Update 'temperature' and 'depth' to match your actual column names\n\n")

# =============================================================================
# Step 5: Test a Simple Model (when data is ready)
# =============================================================================

cat("=== Test Simple Model (when data is ready) ===\n")
cat("Once you've updated the variable names, test with a simple model:\n\n")

test_simple_model <- function() {
  cat("This function will test a simple GLMM when your data is ready:\n")
  cat("
  # Example test:
  if (exists('analysis_data')) {
    # Test with one community metric and one acoustic index
    simple_model <- lmer(your_community_metric ~ H + (1|station), 
                        data = analysis_data, REML = TRUE)
    summary(simple_model)
  }
  ")
}

# =============================================================================
# Step 6: Quick Fixes for Common Issues
# =============================================================================

cat("\n=== Common Issues and Quick Fixes ===\n")
cat("1. If environmental data is already in your datasets:\n")
cat("   - Comment out the env_data loading in the main script\n")
cat("   - Modify prepare_analysis_dataset() to not do the env_data join\n\n")

cat("2. If your acoustic indices have different names:\n")
cat("   - Update line ~104 in fit_community_glmm() function\n\n")

cat("3. If your community metrics have different names:\n")
cat("   - Update lines ~145-146 in fit_all_community_models() function\n\n")

cat("4. For testing with a subset of your data:\n")
cat("   - Add: analysis_data <- analysis_data[1:1000, ]  # Test with first 1000 rows\n\n")

# =============================================================================
# Next Steps
# =============================================================================

cat("=== Next Steps ===\n")
cat("1. Examine the output above\n")
cat("2. Update variable names in 04_glmm_acoustic_community_analysis.R\n") 
cat("3. Test with: source('scripts/04_glmm_acoustic_community_analysis.R')\n")
cat("4. Run with: results <- main_analysis()\n\n")

cat("💡 Tip: Start by uncommenting the last line in the main script to run the analysis!\n")
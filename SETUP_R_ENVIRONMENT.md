# R Environment Setup for GLMM Analysis

## One-Time Setup (Run Once)

### 1. Initialize R Environment
```bash
# From project root directory
R -e "install.packages('renv'); renv::init()"
R -e "renv::restore()"
```

This creates a deterministic R environment with exact package versions from `renv.lock`.

### 2. Verify Setup
```bash
R -e "library(tidyverse); library(lme4); library(lmerTest); cat('✅ R environment ready\n')"
```

## Running GLMM Analysis

### 1. Prepare Data (Python)
```bash
cd python && uv run python FRESH-START-26SEP2025/scripts/04_prepare_for_glmm.py
```

### 2. Run GLMM Analysis (R)  
```bash
Rscript python/FRESH-START-26SEP2025/scripts/04_glmm_analysis_QUIET.R
```

### 3. View Results
- **Analysis log**: `data/processed/glmm_analysis_log.txt`
- **Results tables**: `data/processed/04_glmm_results/tables/`
- **Effect plots**: `data/processed/04_glmm_results/plots/`
- **Model objects**: `data/processed/04_glmm_results/models/`

## What This Setup Gives You

✅ **Deterministic**: Exact package versions locked  
✅ **Simple**: No rpy2 complexity  
✅ **Clean**: CSV → R workflow  
✅ **Reproducible**: Anyone can run with same results  

## File Structure
```
├── renv.lock          # R package versions (like package.json)
├── .Rprofile          # R environment activation  
├── python/FRESH-START-26SEP2025/scripts/
│   ├── 04_prepare_for_glmm.py      # Python data prep
│   └── 04_glmm_analysis_QUIET.R    # R GLMM analysis
└── data/processed/04_glmm_results/  # All outputs
```

This is the R equivalent of your Python `uv` + `pyproject.toml` setup!
# MBON Pipeline Package Documentation

**Version**: 0.1.0  
**Created**: September 30, 2025  
**Purpose**: Standardize data loading, temporal alignment, and preprocessing operations for MBON USC 2025 marine bioacoustics project

## Overview

The `mbon_pipeline` package extracts common patterns from analysis scripts to eliminate code duplication and provide consistent data processing workflows. It consolidates ~200+ lines of repetitive code found across multiple analysis scripts into reusable components.

### Key Benefits

- **DRY Principle**: Eliminates repeated data loading and temporal alignment code
- **Consistency**: Standardizes datetime handling, file paths, and error management
- **Maintainability**: Single place to update data loading logic
- **Testability**: Each component can be unit tested independently
- **Flexibility**: Easy to add new stations, years, or data types
- **Documentation**: Self-documenting through clear class/method names

## Installation

From the project root directory (where `pyproject.toml` is located):

```bash
# Activate your virtual environment
source python/.venv/bin/activate

# Install in development mode
uv pip install -e .
```

## Package Structure

```
src/mbon_pipeline/
├── __init__.py                 # Main package imports
├── core/
│   ├── __init__.py
│   ├── config.py              # AnalysisConfig dataclass
│   └── paths.py               # ProjectPaths class
├── data/
│   ├── __init__.py
│   ├── loaders.py             # MBONDataLoader class
│   └── temporal.py            # TemporalAligner class
└── utils/
    └── __init__.py            # Future utilities
```

## Core Components

### 1. ProjectPaths - Path Management

Handles all file path construction and project structure navigation.

```python
from mbon_pipeline import ProjectPaths

# Initialize (automatically finds project root)
paths = ProjectPaths()

# Access core directories
print(paths.project_root)    # /path/to/mbon-dash-2025
print(paths.data_root)       # /path/to/mbon-dash-2025/data
print(paths.raw_data)        # /path/to/mbon-dash-2025/data/raw
print(paths.processed_data)  # /path/to/mbon-dash-2025/data/processed

# Get data file paths
indices_file = paths.get_indices_path('9M', 2021)
detections_file = paths.get_detections_path('14M', 2021)
temp_file = paths.get_temperature_path('37M', 2021)
spl_file = paths.get_spl_path('9M', 2021)

# Get output paths
output_file = paths.get_aligned_dataset_path(2021)
report_file = paths.get_quality_report_path()
figure_file = paths.get_figure_path('coverage_summary.png')

# Ensure directories exist
paths.ensure_output_dirs()
```

**Key Methods:**
- `get_indices_path(station, year)` - Acoustic indices CSV files
- `get_detections_path(station, year)` - Manual detection Excel files
- `get_temperature_path(station, year)` - Temperature data Excel files
- `get_depth_path(station, year)` - Depth/pressure data Excel files  
- `get_spl_path(station, year)` - SPL data Excel files
- `get_species_metadata_path()` - Species filtering metadata
- `get_aligned_dataset_path(year)` - Output aligned dataset
- `ensure_output_dirs()` - Create output directories if needed

### 2. AnalysisConfig - Configuration Management

Centralizes common analysis parameters with validation.

```python
from mbon_pipeline import AnalysisConfig

# Default configuration
config = AnalysisConfig()
print(config.year)              # 2021
print(config.stations)          # ['9M', '14M', '37M']
print(config.aggregation_hours) # 2

# Custom configuration
config = AnalysisConfig(
    year=2022,
    stations=['9M', '14M'],
    aggregation_hours=1,
    correlation_threshold=0.9
)

# Useful methods
station_year_combos = config.get_station_year_combinations()
config_dict = config.to_dict()
```

**Key Parameters:**
- `year` - Analysis year (default: 2021)
- `stations` - List of station IDs (default: ['9M', '14M', '37M'])
- `aggregation_hours` - Temporal aggregation interval (default: 2)
- `correlation_threshold` - For feature reduction (default: 0.85)
- `target_clusters` - Number of acoustic index clusters (default: 18)
- `spl_window_hours` - SPL matching window size (default: 1.0)

**Predefined Configs:**
```python
from mbon_pipeline.core.config import (
    DEFAULT_CONFIG,
    CONFIG_2021_ALL_STATIONS,
    CONFIG_2021_HOURLY,
    CONFIG_FEATURE_REDUCTION
)
```

### 3. MBONDataLoader - Unified Data Loading

Provides consistent loading interface for all MBON data types with error handling and validation.

```python
from mbon_pipeline import MBONDataLoader, AnalysisConfig, ProjectPaths

config = AnalysisConfig(year=2021, stations=['9M', '14M', '37M'])
paths = ProjectPaths()
loader = MBONDataLoader(config, paths)

# Load acoustic indices
indices_data = loader.load_acoustic_indices()
# Returns: Dict[station_name, DataFrame]

# Load detections with automatic species filtering  
detections_data = loader.load_detections_with_species_filter()
# Returns: Dict[station_name, DataFrame]

# Load all environmental data
env_data = loader.load_environmental_data()
# Returns: Dict with structure:
# {
#     'temperature': {station: DataFrame, ...},
#     'depth': {station: DataFrame, ...}, 
#     'spl': {station: DataFrame, ...}
# }

# Helper methods
acoustic_cols = loader.get_acoustic_index_columns(indices_data['9M'])
species_cols = loader.get_species_columns(detections_data['9M'])
summary = loader.get_loading_summary(indices_data, detections_data, env_data)
```

**Key Features:**
- Automatic datetime parsing and standardization
- Species filtering based on metadata (`det_column_names.csv`)
- Complex SPL datetime handling (Date + Time column combination)
- Consistent error handling and progress reporting
- Data type cleaning for Parquet compatibility
- Station identifier addition

### 4. TemporalAligner - Time-based Operations

Handles temporal alignment, aggregation, and multi-source data merging.

```python
from mbon_pipeline import TemporalAligner, AnalysisConfig

config = AnalysisConfig(aggregation_hours=2)
aligner = TemporalAligner(config)

# Main alignment method - uses detection data as reference grid
aligned_df = aligner.align_to_detection_grid(
    detection_data=detections_data,
    indices_data=indices_data,
    env_data=env_data
)

# Manual aggregation
aggregated_df = aligner.aggregate_to_intervals(
    df=some_dataframe,
    target_hours=2,
    method='mean'
)

# Validation
validation = aligner.validate_temporal_alignment(aligned_df)
print(validation['is_valid'])
print(validation['statistics'])
```

**Key Features:**
- Aligns all data to detection temporal grid (2-hour intervals by default)
- Handles different temporal resolutions (hourly → 2-hourly aggregation)
- Special SPL windowed matching (±1 hour tolerance)
- Datetime flooring to exact interval boundaries
- Data type cleaning for consistency
- Validation and quality checking

## Complete Usage Example

Here's how to replace a typical analysis script:

### Before (Original Script Pattern - ~200 lines)
```python
# Repeated in every script:
def find_project_root():
    # ... 15 lines of path finding logic

def load_acoustic_indices():
    # ... 50 lines of loading logic

def load_detections():
    # ... 40 lines with species filtering

def load_environmental_data():
    # ... 60 lines for temp/depth/SPL

def create_temporal_alignment():
    # ... 80 lines of complex alignment logic
```

### After (Using mbon_pipeline - ~15 lines)
```python
from mbon_pipeline import MBONDataLoader, TemporalAligner, AnalysisConfig, ProjectPaths

# Setup (3 lines)
config = AnalysisConfig(year=2021, stations=['9M', '14M', '37M'])
paths = ProjectPaths()
loader = MBONDataLoader(config, paths)
aligner = TemporalAligner(config)

# Load all data (3 lines)
indices_data = loader.load_acoustic_indices()
detections_data = loader.load_detections_with_species_filter()
env_data = loader.load_environmental_data()

# Align temporally (1 line)
aligned_df = aligner.align_to_detection_grid(detections_data, indices_data, env_data)

# Save results (3 lines)
paths.ensure_output_dirs()
output_file = paths.get_aligned_dataset_path(config.year)
aligned_df.to_parquet(output_file, index=False)

print(f"✓ Processed {len(aligned_df)} records saved to {output_file}")
```

## Updating Existing Scripts

### Script 1: Data Preparation (`01_data_preparation.py`)

**Replace these sections:**
- `find_project_root()` function → `ProjectPaths()`
- `load_acoustic_indices()` → `loader.load_acoustic_indices()`
- `load_manual_detections()` → `loader.load_detections_with_species_filter()`
- `load_environmental_data()` → `loader.load_environmental_data()`
- `create_temporal_alignment()` → `aligner.align_to_detection_grid()`

### Script 2: Feature Reduction (`02_feature_reduction.py`)

**Replace these sections:**
- Path setup → `ProjectPaths()`
- Data loading → `MBONDataLoader`
- Configuration parameters → `AnalysisConfig(correlation_threshold=0.85)`

## Testing

Run the smoke test to verify installation:

```bash
source python/.venv/bin/activate
python python/scripts/test_mbon_pipeline.py
```

Expected output: All 6 tests should pass ✓

## Error Handling

The package includes comprehensive error handling:

- **Missing files**: Warnings with clear file paths
- **Invalid datetime**: Graceful handling with error counts
- **Missing columns**: Warnings about expected vs. found columns
- **Path issues**: Clear error messages for project structure problems

## Extending the Package

### Adding New Data Types

1. Add path methods to `ProjectPaths`:
```python
def get_new_data_path(self, station: str, year: int) -> Path:
    return self.raw_data / "new_data" / f"NewData_{station}_{year}.csv"
```

2. Add loading method to `MBONDataLoader`:
```python
def load_new_data(self) -> Dict[str, pd.DataFrame]:
    # Implementation here
    pass
```

### Adding Analysis-Specific Modules

Create new modules under `src/mbon_pipeline/analysis/` for specific analysis operations while keeping the core infrastructure intact.

## Troubleshooting

### Import Errors
```bash
# Ensure package is installed
uv pip install -e .

# Check you're in the right environment
source python/.venv/bin/activate
```

### Path Detection Issues
```python
# If automatic detection fails, specify manually
from mbon_pipeline import ProjectPaths
paths = ProjectPaths(custom_root="/path/to/mbon-dash-2025")
```

### Missing Data Files
- Check that raw data files exist in expected locations
- Use `paths.get_*_path()` methods to verify file paths
- Review error messages for specific missing files

## Dependencies

Core dependencies (automatically installed):
- `pandas>=1.5.0` - Data manipulation
- `numpy>=1.20.0` - Numerical operations  
- `openpyxl>=3.0.0` - Excel file reading
- `pyarrow>=10.0.0` - Parquet file support
- `scipy>=1.8.0` - Statistical operations
- `scikit-learn>=1.0.0` - Preprocessing and clustering

Optional dependencies:
```bash
# For plotting
uv pip install -e ".[plotting]"

# For analysis (includes marimo, jupyter)  
uv pip install -e ".[analysis]"

# For development (testing, linting)
uv pip install -e ".[dev]"
```

## Version History

- **v0.1.0** (2025-09-30): Initial implementation
  - Core infrastructure (ProjectPaths, AnalysisConfig)
  - Data loaders for all MBON data types
  - Temporal alignment with SPL windowed matching
  - Comprehensive testing and documentation
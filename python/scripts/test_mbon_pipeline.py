#!/usr/bin/env python3
"""
Smoke test for mbon_pipeline package

This script tests the basic functionality of the newly created mbon_pipeline package
without making any changes to existing data or files. It verifies:
- Package imports work correctly
- Path discovery functions properly
- Configuration management works
- Data loaders can be instantiated
- Temporal alignment utilities are functional

Run this after installing the package with:
  uv pip install -e .
"""

import sys
from pathlib import Path

def test_package_imports():
    """Test that all main package components can be imported."""
    print("=" * 60)
    print("TESTING MBON PIPELINE PACKAGE IMPORTS")
    print("=" * 60)
    
    try:
        from mbon_pipeline import MBONDataLoader, TemporalAligner, AnalysisConfig, ProjectPaths
        print("✓ Main imports successful")
        
        # Test individual module imports
        from mbon_pipeline.core.paths import ProjectPaths as PathsClass
        from mbon_pipeline.core.config import AnalysisConfig as ConfigClass
        from mbon_pipeline.data.loaders import MBONDataLoader as LoaderClass
        from mbon_pipeline.data.temporal import TemporalAligner as AlignerClass
        print("✓ Individual module imports successful")
        
        return True
        
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure you're in the python virtual environment")
        print("2. Install the package with: uv pip install -e .")
        print("3. Check that you're running from the project root directory")
        return False

def test_project_paths():
    """Test ProjectPaths functionality."""
    print("\n" + "=" * 60)
    print("TESTING PROJECT PATHS")
    print("=" * 60)
    
    try:
        from mbon_pipeline import ProjectPaths
        
        # Test path discovery
        paths = ProjectPaths()
        print(f"✓ Project root discovered: {paths.project_root}")
        print(f"✓ Data root: {paths.data_root}")
        print(f"✓ Raw data: {paths.raw_data}")
        print(f"✓ Processed data: {paths.processed_data}")
        
        # Test path construction
        indices_path = paths.get_indices_path('9M', 2021)
        detections_path = paths.get_detections_path('14M', 2021)
        temp_path = paths.get_temperature_path('37M', 2021)
        
        print(f"\nPath construction examples:")
        print(f"✓ Indices path: {indices_path.name}")
        print(f"✓ Detections path: {detections_path.name}")
        print(f"✓ Temperature path: {temp_path.name}")
        
        # Check if critical directories exist
        if paths.data_root.exists():
            print(f"✓ Data directory exists")
        else:
            print(f"⚠️ Data directory not found (this is expected if running outside project)")
        
        return True
        
    except Exception as e:
        print(f"✗ ProjectPaths test failed: {e}")
        return False

def test_configuration():
    """Test AnalysisConfig functionality."""
    print("\n" + "=" * 60)
    print("TESTING CONFIGURATION")
    print("=" * 60)
    
    try:
        from mbon_pipeline import AnalysisConfig
        
        # Test default configuration
        config = AnalysisConfig()
        print(f"✓ Default config: {config}")
        print(f"  Year: {config.year}")
        print(f"  Stations: {config.stations}")
        print(f"  Aggregation hours: {config.aggregation_hours}")
        
        # Test custom configuration
        custom_config = AnalysisConfig(
            year=2022,
            stations=['9M', '14M'],
            aggregation_hours=1
        )
        print(f"✓ Custom config: {custom_config}")
        
        # Test configuration methods
        station_year_combos = config.get_station_year_combinations()
        print(f"✓ Station-year combinations: {station_year_combos}")
        
        config_dict = config.to_dict()
        print(f"✓ Config serialization: {len(config_dict)} parameters")
        
        return True
        
    except Exception as e:
        print(f"✗ AnalysisConfig test failed: {e}")
        return False

def test_data_loader():
    """Test MBONDataLoader instantiation and basic methods."""
    print("\n" + "=" * 60)
    print("TESTING DATA LOADER")
    print("=" * 60)
    
    try:
        from mbon_pipeline import MBONDataLoader, AnalysisConfig, ProjectPaths
        
        # Test loader instantiation
        config = AnalysisConfig()
        paths = ProjectPaths()
        loader = MBONDataLoader(config, paths, verbose=False)  # Non-verbose for clean output
        
        print(f"✓ Data loader instantiated")
        print(f"  Config: {loader.config}")
        print(f"  Paths: {loader.paths}")
        
        # Test helper methods (these don't require actual data files)
        import pandas as pd
        
        # Create sample DataFrame to test column identification
        sample_indices_df = pd.DataFrame({
            'datetime': pd.date_range('2021-01-01', periods=5, freq='1H'),
            'station': ['9M'] * 5,
            'ACI': [1.2, 1.3, 1.1, 1.4, 1.2],
            'ADI': [0.8, 0.9, 0.7, 0.8, 0.9],
            'filename': ['file1.wav'] * 5  # Should be excluded
        })
        
        acoustic_cols = loader.get_acoustic_index_columns(sample_indices_df)
        print(f"✓ Acoustic index columns identified: {acoustic_cols}")
        
        sample_detections_df = pd.DataFrame({
            'datetime': pd.date_range('2021-01-01', periods=3, freq='2H'),
            'station': ['9M'] * 3,
            'Yellowfin Tuna': [0, 1, 0],
            'Blue Whale': [1, 0, 1],
            'Date': ['2021-01-01'] * 3  # Should be excluded
        })
        
        species_cols = loader.get_species_columns(sample_detections_df)
        print(f"✓ Species columns identified: {species_cols}")
        
        return True
        
    except Exception as e:
        print(f"✗ MBONDataLoader test failed: {e}")
        return False

def test_temporal_aligner():
    """Test TemporalAligner instantiation and basic methods."""
    print("\n" + "=" * 60)
    print("TESTING TEMPORAL ALIGNER")
    print("=" * 60)
    
    try:
        from mbon_pipeline import TemporalAligner, AnalysisConfig
        import pandas as pd
        
        # Test aligner instantiation
        config = AnalysisConfig(aggregation_hours=2)
        aligner = TemporalAligner(config, verbose=False)  # Non-verbose for clean output
        
        print(f"✓ Temporal aligner instantiated")
        print(f"  Target resolution: {aligner.target_resolution} hours")
        
        # Test aggregation method with sample data
        sample_df = pd.DataFrame({
            'datetime': pd.date_range('2021-01-01', periods=8, freq='1H'),
            'station': ['9M'] * 8,
            'value1': range(8),
            'value2': [x * 2 for x in range(8)]
        })
        
        aggregated_df = aligner.aggregate_to_intervals(sample_df, target_hours=2)
        print(f"✓ Aggregation test: {len(sample_df)} → {len(aggregated_df)} records")
        
        # Test validation method
        validation_result = aligner.validate_temporal_alignment(aggregated_df)
        print(f"✓ Validation result: {validation_result['is_valid']}")
        
        return True
        
    except Exception as e:
        print(f"✗ TemporalAligner test failed: {e}")
        return False

def test_integration():
    """Test basic integration of all components."""
    print("\n" + "=" * 60)
    print("TESTING INTEGRATION")
    print("=" * 60)
    
    try:
        from mbon_pipeline import MBONDataLoader, TemporalAligner, AnalysisConfig, ProjectPaths
        
        # Set up all components
        config = AnalysisConfig(year=2021, stations=['9M', '14M'])
        paths = ProjectPaths()
        loader = MBONDataLoader(config, paths, verbose=False)
        aligner = TemporalAligner(config, verbose=False)
        
        print(f"✓ All components initialized")
        print(f"  Configuration: {config.year}, {len(config.stations)} stations")
        print(f"  Project root: {paths.project_root.name}")
        print(f"  Target resolution: {aligner.target_resolution} hours")
        
        # Test that components can work together (conceptually)
        loading_summary = loader.get_loading_summary({}, {})  # Empty data for testing
        print(f"✓ Loading summary generated")
        
        return True
        
    except Exception as e:
        print(f"✗ Integration test failed: {e}")
        return False

def main():
    """Run all smoke tests."""
    print("MBON Pipeline Package Smoke Test")
    print("This tests basic functionality without accessing actual data files.")
    print()
    
    tests = [
        ("Package Imports", test_package_imports),
        ("Project Paths", test_project_paths),
        ("Configuration", test_configuration),
        ("Data Loader", test_data_loader),
        ("Temporal Aligner", test_temporal_aligner),
        ("Integration", test_integration),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"✗ {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("SMOKE TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        icon = "✓" if result else "✗"
        print(f"{icon} {test_name}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All smoke tests passed! The mbon_pipeline package is ready to use.")
        print("\nNext steps:")
        print("1. Try using the package in your existing scripts")
        print("2. Replace repetitive code with package functions")
        print("3. Test with real data files")
    else:
        print("⚠️ Some tests failed. Check the error messages above.")
        print("Common issues:")
        print("- Package not installed: run 'uv pip install -e .' from project root")
        print("- Wrong directory: make sure you're in the mbon-dash-2025 directory")
        print("- Virtual environment: activate your python virtual environment")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
#!/usr/bin/env python3
"""
Script 3: Community Metrics Calculation
=======================================

Purpose: Calculate comprehensive community-level biological metrics from species detection data
Key Question: What are the community-level biological patterns we want to predict?

This script takes the reduced dataset from Script 2 and creates community-level
biological metrics using a presence/absence approach for consistent scaling across
fish (0-3 intensity) and dolphins (unbounded counts).

Key Approach:
- Dolphins: Combine three call types into single "bottlenose dolphin activity" (binary)
- Fish: Convert to presence/absence (0/1) for consistent scaling
- Shannon diversity: Based on species participation rather than intensity

Key Outputs:
- data/processed/community_metrics_dataset.parquet - Complete analysis-ready dataset
- data/processed/community_metrics_summary.json - Summary statistics and metadata
- figures/03_community_metrics_overview.png - Community patterns visualization
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import json
from datetime import datetime
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

import sys
sys.path.insert(0, '../../../src')
from mbon_pipeline import AnalysisConfig, ProjectPaths, MetadataManager


def main():
    """Main community metrics calculation pipeline."""
    
    print("=" * 60)
    print("SCRIPT 3: COMMUNITY METRICS CALCULATION")
    print("=" * 60)
    print("🎯 Building comprehensive community-level biological metrics")
    print("📊 Input: Reduced dataset from Script 2")
    print("🔬 Approach: Presence/absence for consistent scaling")
    print("🐬 Dolphins: Combined activity across three call types")
    print("🐟 Fish: Presence/absence conversion from 0-3 scale")
    print()

    # Setup
    config = AnalysisConfig()
    paths = ProjectPaths()
    metadata_mgr = MetadataManager()
    
    # ========================================================================
    # 1. LOAD ALIGNED DATASET AND REDUCED ACOUSTIC INDICES LIST
    # ========================================================================
    
    print("📥 LOADING DATA")
    print("-" * 30)
    
    # Load the full aligned dataset (has all species and environmental data)
    aligned_file = paths.processed_data / "aligned_dataset_2021.parquet"
    if not aligned_file.exists():
        raise FileNotFoundError(f"Please run Script 1 first: {aligned_file}")
    
    df = pd.read_parquet(aligned_file)
    print(f"✓ Loaded aligned dataset: {df.shape}")
    
    # Load the list of selected acoustic indices from Script 2
    reduced_file = paths.processed_data / "reduced_acoustic_indices.parquet"
    if not reduced_file.exists():
        raise FileNotFoundError(f"Please run Script 2 first: {reduced_file}")
    
    reduced_df = pd.read_parquet(reduced_file)
    selected_acoustic_indices = [col for col in reduced_df.columns 
                                if col not in ['datetime', 'station']]
    
    print(f"✓ Loaded selected acoustic indices from Script 2: {len(selected_acoustic_indices)}")
    print(f"✓ Date range: {df['datetime'].min()} to {df['datetime'].max()}")
    print(f"✓ Stations: {sorted(df['station'].unique())}")
    
    # Classify columns using metadata
    classification = metadata_mgr.classify_columns(df.columns.tolist())
    
    # Use the selected acoustic indices from Script 2
    acoustic_indices = selected_acoustic_indices
    species_cols = classification['species'] 
    environmental_cols = classification['spl'] + ['Water temp (°C)', 'Water depth (m)']
    
    print(f"✓ Acoustic indices: {len(acoustic_indices)}")
    print(f"✓ Species/detections: {len(species_cols)}")  
    print(f"✓ Environmental: {len([c for c in environmental_cols if c in df.columns])}")
    print()

    # ========================================================================
    # 2. CATEGORIZE AND STANDARDIZE SPECIES DATA
    # ========================================================================
    
    print("🐟 CATEGORIZING AND STANDARDIZING SPECIES")
    print("-" * 45)
    
    # Get species categories from metadata
    det_metadata = metadata_mgr.load_detection_metadata()
    species_categories = {}
    
    for _, row in det_metadata.iterrows():
        if row['keep_species'] == 1:
            species_categories[row['long_name']] = {
                'group': row['group'],
                'type': row['type']
            }
    
    # Categorize species
    fish_species = []
    dolphin_species = []
    anthropogenic_species = []
    unknown_bio = []
    
    for col in species_cols:
        if col in species_categories:
            group = species_categories[col]['group']
            if group == 'fish':
                fish_species.append(col)
            elif group == 'dolphin':
                dolphin_species.append(col)
            elif group in ['vessel', 'other'] and 'anthropogenic' in col.lower():
                anthropogenic_species.append(col)
            elif group == 'other' and 'biological' in col.lower():
                unknown_bio.append(col)
        else:
            # Fallback classification based on naming
            if 'dolphin' in col.lower():
                dolphin_species.append(col)
            elif any(word in col.lower() for word in ['vessel', 'anthropogenic']):
                anthropogenic_species.append(col)
            elif 'biological' in col.lower():
                unknown_bio.append(col)
            else:
                fish_species.append(col)
    
    print(f"Fish species ({len(fish_species)}): {fish_species}")
    print(f"Dolphin call types ({len(dolphin_species)}): {dolphin_species}")
    print(f"Anthropogenic ({len(anthropogenic_species)}): {anthropogenic_species}")
    print(f"Unknown biological ({len(unknown_bio)}): {unknown_bio}")
    print()
    
    # Convert to presence/absence (binary)
    print("🔄 Converting to presence/absence (0/1)...")
    
    # Fish: convert from 0-3 scale to 0/1
    fish_binary = {}
    for col in fish_species:
        fish_binary[f"{col}_present"] = (df[col] > 0).astype(int)
        detection_rate = fish_binary[f"{col}_present"].mean()
        print(f"  • {col:<30}: {detection_rate*100:5.1f}% detection rate")
    
    # Dolphins: combine three call types into single bottlenose activity
    if dolphin_species:
        dolphin_any_activity = (df[dolphin_species].sum(axis=1) > 0).astype(int)
        detection_rate = dolphin_any_activity.mean()
        print(f"  • Bottlenose dolphin (any call) : {detection_rate*100:5.1f}% detection rate")
        print(f"    - Combined from: {len(dolphin_species)} call types")
    
    # Unknown biological
    unknown_bio_binary = {}
    for col in unknown_bio:
        unknown_bio_binary[f"{col}_present"] = (df[col] > 0).astype(int)
        detection_rate = unknown_bio_binary[f"{col}_present"].mean()
        print(f"  • {col:<30}: {detection_rate*100:5.1f}% detection rate")
    
    print()

    # ========================================================================
    # 3. CREATE COMMUNITY METRICS DATASET
    # ========================================================================
    
    print("📊 CALCULATING COMMUNITY METRICS")
    print("-" * 35)
    
    # Start with core columns
    community_df = df[['datetime', 'station']].copy()
    
    # Add individual species presence/absence
    for col, binary_col in fish_binary.items():
        community_df[col] = binary_col
    
    if dolphin_species:
        community_df['bottlenose_dolphin_present'] = dolphin_any_activity
    
    for col, binary_col in unknown_bio_binary.items():
        community_df[col] = binary_col
    
    # Define biological species list (fish + dolphin + unknown bio)
    biological_species_cols = list(fish_binary.keys())
    if dolphin_species:
        biological_species_cols.append('bottlenose_dolphin_present')
    biological_species_cols.extend(unknown_bio_binary.keys())
    
    print(f"✓ Individual species: {len(biological_species_cols)} binary columns")
    
    # Basic community metrics - BINARY APPROACH
    community_df['fish_species_richness_binary'] = sum(fish_binary.values()) if fish_binary else 0
    community_df['total_biological_activity'] = sum(
        [community_df[col] for col in biological_species_cols]
    ) if biological_species_cols else 0
    community_df['total_species_richness_binary'] = community_df['total_biological_activity']  # Same for binary
    
    # INTENSITY-BASED METRICS for fish (to compare approaches)
    if fish_species:
        # Sum of intensity scores across all fish species
        community_df['fish_activity_intensity_sum'] = df[fish_species].sum(axis=1)
        
        # Count of fish species with any activity (>0)
        community_df['fish_species_richness_count'] = (df[fish_species] > 0).sum(axis=1)
        
        # Mean intensity across active fish species
        active_fish_mask = df[fish_species] > 0
        community_df['fish_activity_intensity_mean'] = df[fish_species].where(active_fish_mask).mean(axis=1, skipna=True).fillna(0)
        
        print(f"  • Intensity metrics added for comparison:")
        print(f"    - Fish intensity sum: mean = {community_df['fish_activity_intensity_sum'].mean():.2f}")
        print(f"    - Fish richness count: mean = {community_df['fish_species_richness_count'].mean():.2f}")
        print(f"    - Fish intensity mean: mean = {community_df['fish_activity_intensity_mean'].mean():.2f}")
    else:
        community_df['fish_activity_intensity_sum'] = 0
        community_df['fish_species_richness_count'] = 0
        community_df['fish_activity_intensity_mean'] = 0
    
    # Dolphin activity (binary)
    if dolphin_species:
        community_df['dolphin_activity'] = dolphin_any_activity
    else:
        community_df['dolphin_activity'] = 0
    
    print(f"✓ Binary-based metrics:")
    print(f"  • Mean fish species richness (binary): {community_df['fish_species_richness_binary'].mean():.3f}")
    print(f"  • Mean total species richness (binary): {community_df['total_species_richness_binary'].mean():.3f}")
    print(f"  • Mean biological activity: {community_df['total_biological_activity'].mean():.3f}")
    
    # ========================================================================
    # 4. CALCULATE DIVERSITY METRICS
    # ========================================================================
    
    print("\n🌿 CALCULATING DIVERSITY METRICS")
    print("-" * 35)
    
    def calculate_shannon_diversity_binary(row, species_cols):
        """Calculate Shannon diversity for binary presence/absence data."""
        if not species_cols:
            return 0.0
        
        # For binary data, each species contributes equally if present
        present_species = sum([row[col] for col in species_cols])
        
        if present_species == 0:
            return 0.0
        elif present_species == 1:
            return 0.0  # No diversity with only one species
        
        # For binary data: H' = ln(S) where S is number of species present
        # This is maximum evenness case for presence/absence data
        return np.log(present_species)
    
    def calculate_evenness_binary(shannon_diversity, num_present):
        """Calculate evenness for binary data."""
        if num_present <= 1:
            return 1.0 if num_present == 1 else 0.0  # Perfect evenness with one species
        return shannon_diversity / np.log(num_present)
    
    # Calculate diversity metrics
    if biological_species_cols:
        community_df['shannon_diversity'] = community_df.apply(
            lambda row: calculate_shannon_diversity_binary(row, biological_species_cols), axis=1
        )
        
        community_df['evenness'] = community_df.apply(
            lambda row: calculate_evenness_binary(
                row['shannon_diversity'],
                row['total_biological_activity']
            ), axis=1
        )
        
        # Dominance doesn't make sense for binary data (all present species are equal)
        community_df['dominance'] = community_df.apply(
            lambda row: 1.0 / row['total_biological_activity'] if row['total_biological_activity'] > 0 else 0.0,
            axis=1
        )
    else:
        community_df['shannon_diversity'] = 0.0
        community_df['evenness'] = 0.0
        community_df['dominance'] = 0.0
    
    print(f"✓ Diversity metrics:")
    print(f"  • Mean Shannon diversity: {community_df['shannon_diversity'].mean():.3f}")
    print(f"  • Mean evenness: {community_df['evenness'].mean():.3f}")
    print(f"  • Mean dominance: {community_df['dominance'].mean():.3f}")

    # ========================================================================
    # 5. ACTIVITY THRESHOLDS AND BINARY INDICATORS
    # ========================================================================
    
    print("\n🎯 CALCULATING ACTIVITY THRESHOLDS")
    print("-" * 35)
    
    # Basic binary indicators (any activity)
    community_df['any_fish_activity'] = (community_df['fish_species_richness_binary'] > 0).astype(int)
    community_df['any_biological_activity'] = (community_df['total_biological_activity'] > 0).astype(int)
    
    # Multi-species thresholds
    community_df['multi_fish_species'] = (community_df['fish_species_richness_binary'] >= 2).astype(int)
    community_df['multi_biological_species'] = (community_df['total_biological_activity'] >= 2).astype(int)
    community_df['high_diversity'] = (community_df['total_biological_activity'] >= 3).astype(int)
    
    # Percentile-based thresholds for richness (using binary counts)
    fish_75th = community_df['fish_species_richness_binary'].quantile(0.75)
    fish_90th = community_df['fish_species_richness_binary'].quantile(0.90)
    bio_75th = community_df['total_biological_activity'].quantile(0.75)
    bio_90th = community_df['total_biological_activity'].quantile(0.90)
    
    community_df['fish_richness_75th'] = (community_df['fish_species_richness_binary'] >= fish_75th).astype(int)
    community_df['fish_richness_90th'] = (community_df['fish_species_richness_binary'] >= fish_90th).astype(int)
    community_df['bio_richness_75th'] = (community_df['total_biological_activity'] >= bio_75th).astype(int)
    community_df['bio_richness_90th'] = (community_df['total_biological_activity'] >= bio_90th).astype(int)
    
    print(f"✓ Activity thresholds:")
    print(f"  • Any fish activity: {community_df['any_fish_activity'].mean()*100:.1f}% of records")
    print(f"  • Multi-fish species events: {community_df['multi_fish_species'].mean()*100:.1f}% of records")
    print(f"  • Multi-biological species events: {community_df['multi_biological_species'].mean()*100:.1f}% of records")
    print(f"  • High diversity events: {community_df['high_diversity'].mean()*100:.1f}% of records")
    print(f"  • Fish richness 75th: {fish_75th:.1f} species")
    print(f"  • Fish richness 90th: {fish_90th:.1f} species")

    # ========================================================================
    # 6. ADD PREDICTOR VARIABLES (ACOUSTIC + ENVIRONMENTAL + TEMPORAL)
    # ========================================================================
    
    print("\n⏰ ADDING PREDICTOR VARIABLES")
    print("-" * 35)
    
    # Temporal features
    community_df['hour'] = community_df['datetime'].dt.hour
    community_df['day_of_year'] = community_df['datetime'].dt.dayofyear
    community_df['month'] = community_df['datetime'].dt.month
    community_df['season'] = community_df['month'].map({
        12: 'Winter', 1: 'Winter', 2: 'Winter',
        3: 'Spring', 4: 'Spring', 5: 'Spring',
        6: 'Summer', 7: 'Summer', 8: 'Summer',
        9: 'Fall', 10: 'Fall', 11: 'Fall'
    })
    
    # Day/night classification (approximate for South Carolina latitude)
    community_df['is_day'] = ((community_df['hour'] >= 6) & (community_df['hour'] < 20)).astype(int)
    
    # Add environmental data
    env_added = 0
    for env_col in environmental_cols:
        if env_col in df.columns:
            community_df[env_col] = df[env_col]
            env_added += 1
    
    # Add all acoustic indices
    for acoustic_col in acoustic_indices:
        community_df[acoustic_col] = df[acoustic_col]
    
    # Store vessel data separately for impact analysis (not as standard covariate)
    vessel_data = {}
    if anthropogenic_species:
        vessel_data['vessel_activity'] = df[anthropogenic_species].sum(axis=1)
        vessel_data['vessel_present'] = (vessel_data['vessel_activity'] > 0).astype(int)
        vessel_present = vessel_data['vessel_present'].mean()
        print(f"  • Vessel data available: {vessel_present*100:.1f}% of records have vessel activity")
        print(f"    (Stored separately for impact analysis)")
    else:
        vessel_data['vessel_activity'] = pd.Series(0, index=community_df.index)
        vessel_data['vessel_present'] = pd.Series(0, index=community_df.index)
    
    print(f"✓ Predictor variables added (generalizable model):")
    print(f"  • Temporal: 6 features (hour, day_of_year, month, season, is_day)")
    print(f"  • Environmental: {env_added} features")
    print(f"  • Acoustic indices: {len(acoustic_indices)} features")
    print(f"  • Anthropogenic: EXCLUDED from main dataset (stored separately)")

    # ========================================================================
    # 7. SAVE COMMUNITY METRICS DATASETS (DUAL APPROACH)
    # ========================================================================
    
    print(f"\n💾 SAVING COMMUNITY METRICS DATASETS")
    print("-" * 45)
    
    # Save main dataset (vessel-naive for general use)
    output_file = paths.processed_data / "community_metrics_dataset.parquet"
    community_df.to_parquet(output_file, index=False)
    
    # Save vessel-aware dataset for impact analysis
    community_with_vessels = community_df.copy()
    for vessel_col, vessel_values in vessel_data.items():
        community_with_vessels[vessel_col] = vessel_values
    
    vessel_output_file = paths.processed_data / "community_metrics_with_vessels.parquet"
    community_with_vessels.to_parquet(vessel_output_file, index=False)
    
    # Count different column types
    community_metrics = [col for col in community_df.columns if any(
        keyword in col.lower() for keyword in 
        ['fish', 'dolphin', 'biological', 'species', 'shannon', 'evenness', 'dominance', 'diversity', 'richness']
    )]
    temporal_cols = ['hour', 'day_of_year', 'month', 'season', 'is_day', 'datetime']
    
    print(f"✓ PRIMARY dataset (generalizable) saved: {output_file}")
    print(f"✓ IMPACT dataset (with vessels) saved: {vessel_output_file}")
    print(f"✓ Dataset shape: {community_df.shape}")
    print(f"✓ Records: {len(community_df):,}")
    print(f"✓ Column breakdown (primary dataset):")
    print(f"  • Community metrics: {len(community_metrics)}")
    print(f"  • Acoustic indices: {len(acoustic_indices)}")
    print(f"  • Environmental: {env_added}")
    print(f"  • Temporal: {len(temporal_cols)}")
    print(f"  • Other (station): 1")
    print(f"✓ Impact dataset adds: vessel_activity, vessel_present")
    
    # Create summary statistics
    summary_dict = create_summary_report(community_df, community_metrics, acoustic_indices, 
                                       fish_species, dolphin_species, unknown_bio)
    
    # Save summary
    summary_file = paths.processed_data / "community_metrics_summary.json"
    with open(summary_file, 'w') as f:
        json.dump(summary_dict, f, indent=2, default=str)
    
    print(f"✓ Summary report saved: {summary_file}")
    
    # Create visualization
    create_community_overview_plot(community_df, community_metrics[:8], paths)
    
    print()
    print("=" * 60)
    print("🎉 COMMUNITY METRICS CALCULATION COMPLETED!")
    print("=" * 60)
    print(f"📊 KEY RESULTS:")
    print(f"   • Biological species: {len(fish_species)} fish + 1 dolphin + {len(unknown_bio)} other")
    print(f"   • Approaches: Binary (presence/absence) + Intensity (fish only)")
    print(f"   • Mean species richness (binary): {community_df['total_biological_activity'].mean():.2f}")
    print(f"   • Community activity: {community_df['any_biological_activity'].mean()*100:.1f}% of time periods")
    print(f"   • Two datasets: General use + Impact analysis (with vessels)")
    print(f"   • Dataset ready for correlation analysis (Script 4)")
    print()
    print("🔄 READY FOR SCRIPT 4: Acoustic-Community Correlation Analysis")
    
    return community_df


def create_summary_report(community_df, community_metrics, acoustic_indices, 
                         fish_species, dolphin_species, unknown_bio):
    """Create comprehensive summary report."""
    
    summary = {
        'generation_timestamp': datetime.now().isoformat(),
        'approach': 'presence_absence_binary',
        'dataset_info': {
            'total_records': len(community_df),
            'date_range': {
                'start': community_df['datetime'].min(),
                'end': community_df['datetime'].max()
            },
            'stations': sorted(community_df['station'].unique()),
            'total_columns': len(community_df.columns)
        },
        'species_info': {
            'fish_species': len(fish_species),
            'dolphin_call_types_combined': len(dolphin_species),
            'unknown_biological': len(unknown_bio),
            'total_biological_species': len(fish_species) + (1 if dolphin_species else 0) + len(unknown_bio)
        },
        'community_metrics_summary': {},
        'column_counts': {
            'community_metrics': len(community_metrics),
            'acoustic_indices': len(acoustic_indices),
            'environmental': len([c for c in community_df.columns if 'temp' in c.lower() or 'depth' in c.lower() or 'spl' in c.lower()]),
            'temporal': 6
        }
    }
    
    # Add summary statistics for key community metrics
    key_metrics = ['total_biological_activity', 'fish_species_richness_binary', 'fish_activity_intensity_sum',
                   'shannon_diversity', 'any_biological_activity', 'any_fish_activity']
    
    for metric in key_metrics:
        if metric in community_df.columns:
            summary['community_metrics_summary'][metric] = {
                'mean': float(community_df[metric].mean()),
                'std': float(community_df[metric].std()),
                'min': float(community_df[metric].min()),
                'max': float(community_df[metric].max())
            }
    
    return summary


def create_community_overview_plot(community_df, key_metrics, paths):
    """Create overview visualization of community metrics."""
    
    print("📈 Creating community metrics overview plot...")
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Community Metrics Overview (Presence/Absence Approach)', 
                 fontsize=16, fontweight='bold')
    
    # Plot 1: Species richness distribution
    ax1 = axes[0, 0]
    richness_counts = community_df['total_biological_activity'].value_counts().sort_index()
    ax1.bar(richness_counts.index, richness_counts.values, alpha=0.7, color='steelblue')
    ax1.set_xlabel('Number of Species Present')
    ax1.set_ylabel('Number of Time Periods')
    ax1.set_title('Species Richness Distribution (Binary)')
    ax1.grid(True, alpha=0.3)
    
    # Add value labels
    for i, v in zip(richness_counts.index, richness_counts.values):
        ax1.text(i, v + max(richness_counts.values)*0.01, str(v), ha='center', va='bottom', fontsize=9)
    
    # Plot 2: Activity patterns by hour
    ax2 = axes[0, 1]
    hourly_activity = community_df.groupby('hour')['any_biological_activity'].mean()
    ax2.plot(hourly_activity.index, hourly_activity.values * 100, 'o-', linewidth=2, markersize=4)
    ax2.set_xlabel('Hour of Day')
    ax2.set_ylabel('% Time Periods with Activity')
    ax2.set_title('Diel Pattern of Biological Activity')
    ax2.grid(True, alpha=0.3)
    ax2.set_xticks(range(0, 24, 4))
    
    # Plot 3: Seasonal patterns
    ax3 = axes[1, 0]
    seasonal_stats = community_df.groupby('season').agg({
        'total_biological_activity': 'mean',
        'any_biological_activity': lambda x: x.mean() * 100
    })
    
    season_order = ['Spring', 'Summer', 'Fall', 'Winter']
    seasonal_reordered = seasonal_stats.reindex(season_order)
    
    x = range(len(season_order))
    width = 0.35
    
    bars1 = ax3.bar([i - width/2 for i in x], seasonal_reordered['total_biological_activity'], 
                    width, label='Mean Species Richness', alpha=0.7)
    ax3_twin = ax3.twinx()
    bars2 = ax3_twin.bar([i + width/2 for i in x], seasonal_reordered['any_biological_activity'], 
                         width, label='% Time with Activity', alpha=0.7, color='orange')
    
    ax3.set_xlabel('Season')
    ax3.set_ylabel('Mean Species Richness', color='blue')
    ax3_twin.set_ylabel('% Time with Activity', color='orange')
    ax3.set_title('Seasonal Community Patterns')
    ax3.set_xticks(x)
    ax3.set_xticklabels(season_order)
    
    # Plot 4: Station differences
    ax4 = axes[1, 1]
    station_stats = community_df.groupby('station').agg({
        'total_biological_activity': 'mean',
        'shannon_diversity': 'mean',
        'any_biological_activity': lambda x: x.mean() * 100
    })
    
    stations = station_stats.index
    x = range(len(stations))
    width = 0.25
    
    ax4.bar([i - width for i in x], station_stats['total_biological_activity'], 
            width, label='Mean Richness', alpha=0.7)
    ax4.bar(x, station_stats['shannon_diversity'], 
            width, label='Shannon Diversity', alpha=0.7)
    ax4_twin = ax4.twinx()
    ax4_twin.bar([i + width for i in x], station_stats['any_biological_activity'], 
                 width, label='% Activity', alpha=0.7, color='red')
    
    ax4.set_xlabel('Station')
    ax4.set_ylabel('Community Metrics')
    ax4_twin.set_ylabel('% Time with Activity', color='red')
    ax4.set_title('Station Differences')
    ax4.set_xticks(x)
    ax4.set_xticklabels(stations)
    ax4.legend(loc='upper left')
    ax4_twin.legend(loc='upper right')
    
    plt.tight_layout()
    
    # Save plot
    fig_path = paths.get_figure_path('03_community_metrics_overview.png')
    plt.savefig(fig_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"✓ Community overview plot saved: {fig_path}")


if __name__ == "__main__":
    community_dataset = main()
#!/usr/bin/env python3
"""
Simple Clustering Visualization

Create clear visualizations showing the corrected clustering results.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import sys
sys.path.insert(0, '../../src')
from mbon_pipeline import AnalysisConfig, ProjectPaths, FeatureReducer


def main():
    # Load data and run corrected feature reduction
    config = AnalysisConfig(year=2021, stations=['9M', '14M', '37M'], correlation_threshold=0.85)
    paths = ProjectPaths()
    df = pd.read_parquet(paths.get_aligned_dataset_path(config.year))
    
    reducer = FeatureReducer(config, verbose=False)
    result = reducer.reduce(df)
    
    # Create 4-panel visualization
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle(f'Feature Reduction Results: {len(result.clean_indices)} → {len(result.selected_indices)} Indices via {result.optimal_clusters} Clusters', 
                 fontsize=16, fontweight='bold')
    
    # Panel 1: Silhouette optimization
    ax1 = axes[0, 0]
    cluster_nums = list(result.silhouette_scores.keys())
    sil_scores = list(result.silhouette_scores.values())
    ax1.plot(cluster_nums, sil_scores, 'bo-', linewidth=2, markersize=6)
    ax1.axvline(result.optimal_clusters, color='red', linestyle='--', linewidth=2,
                label=f'Optimal: {result.optimal_clusters}')
    ax1.set_xlabel('Number of Clusters')
    ax1.set_ylabel('Silhouette Score')
    ax1.set_title('Dynamic Cluster Optimization')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Panel 2: Cluster size distribution
    ax2 = axes[0, 1]
    cluster_sizes = list(result.cluster_sizes.values())
    cluster_ids = list(result.cluster_sizes.keys())
    bars = ax2.bar(cluster_ids, cluster_sizes, alpha=0.7, color='steelblue')
    ax2.set_xlabel('Cluster ID')
    ax2.set_ylabel('Number of Indices')
    ax2.set_title('Cluster Size Distribution')
    
    # Add value labels on bars
    for bar, size in zip(bars, cluster_sizes):
        ax2.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.1,
                str(size), ha='center', va='bottom', fontsize=8)
    
    # Panel 3: Top high correlations
    ax3 = axes[1, 0]
    if result.high_corr_pairs:
        top_corrs = sorted(result.high_corr_pairs, key=lambda x: x['correlation'], reverse=True)[:15]
        corr_vals = [x['correlation'] for x in top_corrs]
        labels = [f"{x['index1'][:10]}...↔{x['index2'][:10]}..." for x in top_corrs]
        
        y_pos = range(len(corr_vals))
        ax3.barh(y_pos, corr_vals, color='coral', alpha=0.7)
        ax3.set_yticks(y_pos)
        ax3.set_yticklabels(labels, fontsize=8)
        ax3.set_xlabel('Absolute Correlation')
        ax3.set_title(f'Top High Correlations (>{result.corr_threshold})')
        ax3.axvline(result.corr_threshold, color='red', linestyle='--', alpha=0.7)
    
    # Panel 4: Selected representatives summary
    ax4 = axes[1, 1]
    
    # Show selected indices by category
    selected_categories = {
        'Temporal': ['KURTt', 'VARt', 'EVNtFraction', 'ACTtCount', 'ACTtMean'],
        'Spectral': ['ZCR', 'LEQf', 'BGNf', 'NBPEAKS', 'ECU'],
        'Diversity': ['H_gamma', 'ADI', 'ACI', 'nROI'], 
        'Activity': ['ACTspCount', 'ROU', 'EPS_KURT'],
        'Biological': ['Bottlenose dolphin echolocation']
    }
    
    y_pos = 0.9
    for category, indices in selected_categories.items():
        selected_in_cat = [idx for idx in result.selected_indices if idx in indices]
        if selected_in_cat:
            ax4.text(0.05, y_pos, f"{category} ({len(selected_in_cat)}):", 
                    fontweight='bold', transform=ax4.transAxes, fontsize=11)
            y_pos -= 0.05
            for idx in selected_in_cat:
                ax4.text(0.1, y_pos, f"• {idx}", transform=ax4.transAxes, fontsize=9)
                y_pos -= 0.04
            y_pos -= 0.03
    
    ax4.set_xlim(0, 1)
    ax4.set_ylim(0, 1)
    ax4.axis('off')
    ax4.set_title('Selected Representatives by Category', fontweight='bold')
    
    plt.tight_layout()
    
    # Save visualization
    fig_path = paths.get_figure_path('corrected_clustering_analysis.png')
    plt.savefig(fig_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"✓ Corrected clustering visualization saved: {fig_path}")
    
    # Create detailed cluster analysis text output
    create_cluster_analysis_text(df, result, paths)


def create_cluster_analysis_text(df, result, paths):
    """Create detailed text analysis of cluster contents."""
    
    acoustic_df = df[result.clean_indices].copy()
    
    # Create detailed cluster report
    report_lines = []
    report_lines.append("DETAILED CLUSTER ANALYSIS")
    report_lines.append("=" * 60)
    report_lines.append(f"Total acoustic indices: {len(result.clean_indices)}")
    report_lines.append(f"Optimal clusters found: {result.optimal_clusters}")
    report_lines.append(f"Selected representatives: {len(result.selected_indices)}")
    report_lines.append(f"Silhouette score: {result.best_silhouette:.3f}")
    report_lines.append(f"High correlations removed: {len(result.high_corr_pairs)} pairs > {result.corr_threshold}")
    report_lines.append("")
    
    for cluster_id in range(result.optimal_clusters):
        cluster_mask = np.array(result.cluster_labels) == cluster_id
        cluster_indices = [result.clean_indices[i] for i in range(len(result.clean_indices)) if cluster_mask[i]]
        
        report_lines.append(f"CLUSTER {cluster_id} ({len(cluster_indices)} indices)")
        report_lines.append("-" * 50)
        
        # Find representative
        representative = None
        for idx in result.selected_indices:
            if idx in cluster_indices:
                representative = idx
                break
        
        report_lines.append(f"Representative: {representative}")
        if representative:
            rep_stats = acoustic_df[representative].describe()
            report_lines.append(f"  Mean: {rep_stats['mean']:.3f}, Std: {rep_stats['std']:.3f}, Var: {acoustic_df[representative].var():.3f}")
        
        report_lines.append("All members:")
        for i, idx in enumerate(cluster_indices, 1):
            is_rep = "★" if idx == representative else " "
            mean_val = acoustic_df[idx].mean()
            var_val = acoustic_df[idx].var()
            report_lines.append(f"  {is_rep} {i:2d}. {idx:<30} (mean: {mean_val:8.3f}, var: {var_val:8.3f})")
        
        # Internal correlations
        if len(cluster_indices) > 1:
            cluster_corr = acoustic_df[cluster_indices].corr().abs()
            # Get upper triangle (avoid diagonal)
            upper_tri = cluster_corr.where(np.triu(np.ones(cluster_corr.shape), k=1).astype(bool))
            correlations = upper_tri.stack().dropna()
            if len(correlations) > 0:
                report_lines.append(f"Internal correlations: mean={correlations.mean():.3f}, max={correlations.max():.3f}")
        
        report_lines.append("")
    
    # Save text report
    report_path = paths.processed_data / "detailed_cluster_analysis.txt"
    with open(report_path, 'w') as f:
        f.write('\n'.join(report_lines))
    
    print(f"✓ Detailed cluster analysis text: {report_path}")


if __name__ == "__main__":
    main()
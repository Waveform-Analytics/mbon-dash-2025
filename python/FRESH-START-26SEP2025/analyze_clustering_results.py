#!/usr/bin/env python3
"""
Detailed Analysis and Visualization of Feature Reduction Results

This script provides in-depth analysis of the clustering results from Script 2,
including correlation matrices, dendrograms, cluster visualizations, and 
detailed breakdowns of what indices were grouped together.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import json
from scipy.cluster.hierarchy import dendrogram, linkage
from scipy.spatial.distance import squareform
from sklearn.manifold import TSNE
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

import sys
sys.path.insert(0, '../../src')
from mbon_pipeline import AnalysisConfig, ProjectPaths, FeatureReducer


def main():
    print("=" * 70)
    print("DETAILED CLUSTERING ANALYSIS FOR FEATURE REDUCTION")
    print("=" * 70)
    
    # Load data and run corrected feature reduction
    config = AnalysisConfig(year=2021, stations=['9M', '14M', '37M'], correlation_threshold=0.85)
    paths = ProjectPaths()
    
    df = pd.read_parquet(paths.get_aligned_dataset_path(config.year))
    print(f"✓ Loaded aligned dataset: {df.shape}")
    
    # Run feature reduction with corrected logic
    print("\n🔧 RUNNING CORRECTED FEATURE REDUCTION")
    print("-" * 45)
    reducer = FeatureReducer(config, verbose=True)
    result = reducer.reduce(df)
    
    print(f"\n✅ CORRECTED RESULTS:")
    print(f"   • True acoustic indices: {len(result.clean_indices)} (should be ~64)")
    print(f"   • Selected representatives: {len(result.selected_indices)}")
    print(f"   • Optimal clusters: {result.optimal_clusters}")
    print(f"   • Silhouette score: {result.best_silhouette:.3f}")
    
    # Create comprehensive visualizations
    create_detailed_visualizations(df, result, paths, config)
    
    # Analyze cluster contents
    analyze_cluster_contents(df, result)
    
    print("\n" + "=" * 70)
    print("🎨 COMPREHENSIVE VISUALIZATIONS CREATED")
    print("=" * 70)
    print(f"Check: {paths.get_figures_dir()}/ for detailed cluster analysis plots")


def create_detailed_visualizations(df, result, paths, config):
    """Create comprehensive visualizations of clustering results."""
    
    print("\n📊 CREATING DETAILED VISUALIZATIONS")
    print("-" * 40)
    
    # Get correlation matrix for true acoustic indices
    acoustic_df = df[result.clean_indices].copy()
    acoustic_df = acoustic_df.dropna(axis=1, how='all')
    acoustic_df = acoustic_df.loc[:, acoustic_df.var() > 0]
    corr_matrix = acoustic_df.corr()
    
    # Create comprehensive 6-panel figure
    fig = plt.figure(figsize=(24, 16))
    gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
    
    # Panel 1: Full correlation matrix with clustering order
    ax1 = fig.add_subplot(gs[0, :2])
    
    # Reorder correlation matrix by clusters
    cluster_order = get_cluster_order(result.cluster_labels, result.clean_indices)
    reordered_corr = corr_matrix.loc[cluster_order, cluster_order]
    
    # Create correlation heatmap with cluster boundaries
    im = ax1.imshow(reordered_corr.abs().values, cmap='viridis', aspect='auto')
    
    # Add cluster boundary lines
    boundaries = get_cluster_boundaries(result.cluster_labels, cluster_order)
    for boundary in boundaries[:-1]:  # Don't draw line after last cluster
        ax1.axhline(y=boundary-0.5, color='red', linewidth=2)
        ax1.axvline(x=boundary-0.5, color='red', linewidth=2)
    
    ax1.set_title(f'Correlation Matrix Ordered by Clusters (n={result.optimal_clusters})', fontsize=14, fontweight='bold')
    ax1.set_xlabel('Acoustic Indices')
    ax1.set_ylabel('Acoustic Indices')
    
    # Add colorbar
    cbar = plt.colorbar(im, ax=ax1, shrink=0.8)
    cbar.set_label('Absolute Correlation')
    
    # Panel 2: Dendrogram
    ax2 = fig.add_subplot(gs[0, 2])
    distance_matrix = 1 - corr_matrix.abs()
    
    # Create linkage for dendrogram
    linkage_matrix = linkage(squareform(distance_matrix), method='ward')
    
    # Plot dendrogram
    dendrogram(linkage_matrix, ax=ax2, orientation='top', 
               labels=corr_matrix.columns, leaf_rotation=90)
    ax2.set_title('Hierarchical Clustering Dendrogram', fontweight='bold')
    ax2.tick_params(axis='x', labelsize=8)
    
    # Panel 3: Silhouette optimization curve
    ax3 = fig.add_subplot(gs[1, 0])
    cluster_nums = list(result.silhouette_scores.keys())
    sil_scores = list(result.silhouette_scores.values())
    
    ax3.plot(cluster_nums, sil_scores, 'bo-', linewidth=2, markersize=8)
    ax3.axvline(result.optimal_clusters, color='red', linestyle='--', linewidth=2,
                label=f'Optimal: {result.optimal_clusters}')
    ax3.set_xlabel('Number of Clusters')
    ax3.set_ylabel('Silhouette Score')
    ax3.set_title('Cluster Optimization Curve', fontweight='bold')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    
    # Panel 4: t-SNE visualization of indices
    ax4 = fig.add_subplot(gs[1, 1])
    
    # Standardize data for t-SNE
    scaler = StandardScaler()
    scaled_data = scaler.fit_transform(acoustic_df.T)  # Transpose to cluster indices, not observations
    
    # Run t-SNE
    tsne = TSNE(n_components=2, random_state=42, perplexity=min(30, len(result.clean_indices)//2))
    tsne_result = tsne.fit_transform(scaled_data)
    
    # Color points by cluster
    colors = plt.cm.Set3(np.linspace(0, 1, result.optimal_clusters))
    for cluster_id in range(result.optimal_clusters):
        mask = np.array(result.cluster_labels) == cluster_id
        cluster_indices = [result.clean_indices[i] for i in range(len(result.clean_indices)) if mask[i]]
        
        # Plot cluster points
        cluster_tsne = tsne_result[mask]
        ax4.scatter(cluster_tsne[:, 0], cluster_tsne[:, 1], 
                   c=[colors[cluster_id]], s=50, alpha=0.7, 
                   label=f'Cluster {cluster_id} ({len(cluster_indices)})')
        
        # Highlight selected representatives
        selected_in_cluster = [idx for idx in result.selected_indices if idx in cluster_indices]
        for selected_idx in selected_in_cluster:
            idx_pos = result.clean_indices.index(selected_idx)
            ax4.scatter(tsne_result[idx_pos, 0], tsne_result[idx_pos, 1], 
                       c='red', s=200, marker='*', edgecolors='black', linewidth=2)
    
    ax4.set_xlabel('t-SNE Dimension 1')
    ax4.set_ylabel('t-SNE Dimension 2') 
    ax4.set_title('t-SNE Visualization of Acoustic Indices\\n(★ = Selected Representatives)', fontweight='bold')
    ax4.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    
    # Panel 5: Cluster size distribution
    ax5 = fig.add_subplot(gs[1, 2])
    cluster_sizes = list(result.cluster_sizes.values())
    cluster_ids = list(result.cluster_sizes.keys())
    
    bars = ax5.bar(cluster_ids, cluster_sizes, color=colors[:len(cluster_ids)], alpha=0.7)
    ax5.set_xlabel('Cluster ID')
    ax5.set_ylabel('Number of Indices')
    ax5.set_title('Cluster Size Distribution', fontweight='bold')
    
    # Add value labels on bars
    for bar, size in zip(bars, cluster_sizes):
        ax5.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.5,
                str(size), ha='center', va='bottom', fontweight='bold')
    
    # Panel 6: Top high correlations
    ax6 = fig.add_subplot(gs[2, :])
    
    if result.high_corr_pairs:
        top_corrs = sorted(result.high_corr_pairs, key=lambda x: x['correlation'], reverse=True)[:15]
        corr_vals = [x['correlation'] for x in top_corrs]
        labels = [f"{x['index1'][:12]}...\\n↕\\n{x['index2'][:12]}..." for x in top_corrs]
        
        bars = ax6.bar(range(len(corr_vals)), corr_vals, color='coral', alpha=0.7)
        ax6.set_xticks(range(len(labels)))
        ax6.set_xticklabels(labels, rotation=45, ha='right', fontsize=10)
        ax6.set_ylabel('Absolute Correlation')
        ax6.set_title(f'Top 15 High Correlations (>{result.corr_threshold})', fontweight='bold')
        ax6.axhline(y=result.corr_threshold, color='red', linestyle='--', alpha=0.7)
        
        # Add correlation values on bars
        for bar, corr in zip(bars, corr_vals):
            ax6.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.005,
                    f'{corr:.3f}', ha='center', va='bottom', fontsize=8)
    else:
        ax6.text(0.5, 0.5, 'No high correlations found\\nabove threshold', 
                ha='center', va='center', transform=ax6.transAxes, fontsize=14)
        ax6.set_title('High Correlations')
    
    plt.suptitle(f'Comprehensive Feature Reduction Analysis\\n' + 
                 f'{len(result.clean_indices)} Indices → {len(result.selected_indices)} Representatives ' + 
                 f'via {result.optimal_clusters} Clusters (Silhouette: {result.best_silhouette:.3f})',
                 fontsize=16, fontweight='bold', y=0.98)
    
    # Save the comprehensive plot
    fig_path = paths.get_figure_path('clustering_comprehensive_analysis.png')
    plt.savefig(fig_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"✓ Comprehensive clustering analysis: {fig_path}")


def get_cluster_order(cluster_labels, clean_indices):
    """Get indices ordered by cluster membership."""
    cluster_order = []
    n_clusters = len(set(cluster_labels))
    
    for cluster_id in range(n_clusters):
        cluster_indices = [clean_indices[i] for i in range(len(clean_indices)) 
                          if cluster_labels[i] == cluster_id]
        cluster_order.extend(cluster_indices)
    
    return cluster_order


def get_cluster_boundaries(cluster_labels, cluster_order):
    """Get positions where cluster boundaries should be drawn."""
    boundaries = []
    current_pos = 0
    n_clusters = len(set(cluster_labels))
    
    for cluster_id in range(n_clusters):
        cluster_size = sum(1 for label in cluster_labels if label == cluster_id)
        current_pos += cluster_size
        boundaries.append(current_pos)
    
    return boundaries


def analyze_cluster_contents(df, result):
    """Analyze and display the contents of each cluster."""
    
    print("\n🔍 DETAILED CLUSTER ANALYSIS")
    print("-" * 35)
    
    acoustic_df = df[result.clean_indices].copy()
    
    for cluster_id in range(result.optimal_clusters):
        cluster_mask = np.array(result.cluster_labels) == cluster_id
        cluster_indices = [result.clean_indices[i] for i in range(len(result.clean_indices)) if cluster_mask[i]]
        
        print(f"\n📊 CLUSTER {cluster_id} ({len(cluster_indices)} indices):")
        print("-" * 50)
        
        # Find the selected representative
        representative = None
        for idx in result.selected_indices:
            if idx in cluster_indices:
                representative = idx
                break
        
        print(f"🎯 REPRESENTATIVE: {representative}")
        print(f"   Mean: {acoustic_df[representative].mean():.3f}")
        print(f"   Std:  {acoustic_df[representative].std():.3f}")
        print(f"   Variance: {acoustic_df[representative].var():.3f}")
        
        print(f"\n📋 ALL MEMBERS:")
        for i, idx in enumerate(cluster_indices, 1):
            is_rep = "★" if idx == representative else " "
            mean_val = acoustic_df[idx].mean()
            var_val = acoustic_df[idx].var()
            print(f"   {is_rep} {i:2d}. {idx:<25} (mean: {mean_val:8.3f}, var: {var_val:8.3f})")
        
        # Show internal correlations within cluster
        if len(cluster_indices) > 1:
            cluster_corr = acoustic_df[cluster_indices].corr().abs()
            cluster_corr = cluster_corr.where(np.triu(np.ones(cluster_corr.shape), k=1).astype(bool))
            max_corr = cluster_corr.max().max()
            min_corr = cluster_corr.min().min()
            mean_corr = cluster_corr.stack().mean()
            
            print(f"\n🔗 INTERNAL CORRELATIONS:")
            print(f"   Mean: {mean_corr:.3f}, Min: {min_corr:.3f}, Max: {max_corr:.3f}")


if __name__ == "__main__":
    main()
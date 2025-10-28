import marimo

__generated_with = "0.16.0"
app = marimo.App(width="medium")


@app.cell
def _(mo):
    mo.md(
        r"""
    #03 Community Metrics

    """
    )
    return


@app.cell
def _():
    import marimo as mo

    import pandas as pd
    import numpy as np
    import matplotlib.pyplot as plt
    import seaborn as sns
    import json
    from datetime import datetime
    from pathlib import Path

    from sklearn.ensemble import RandomForestRegressor
    from sklearn.preprocessing import StandardScaler

    from scipy.cluster import hierarchy
    from scipy.spatial.distance import squareform

    from helper_functions import find_project_root
    return (
        RandomForestRegressor,
        StandardScaler,
        find_project_root,
        hierarchy,
        json,
        mo,
        np,
        pd,
        plt,
        squareform,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""## Community metrics calculation""")
    return


@app.cell
def _(find_project_root, json, pd):
    PROJECT_ROOT = find_project_root()

    # Load the temporally aligned dataset
    aligned_file = PROJECT_ROOT/"data"/"processed"/"df_combined.parquet"
    df_combined = pd.read_parquet(aligned_file)

    # Load the column lookup table
    lookup_path = PROJECT_ROOT/"data"/"processed"/"lookup_table.json"

    # Read the JSON file into a dictionary
    with open(lookup_path, 'r') as f:
        lookup_table = json.load(f)
    return df_combined, lookup_table


@app.cell
def _(df_combined, lookup_table, pd):
    # Get all detection columns
    detection_cols = [k for k, v in lookup_table.items() if v == 'detection']

    # Filter to ONLY fish species (exclude dolphins, vessel, unknowns)
    fish_species = [
        'Black drum',
        'Oyster toadfish grunt',
        'Oyster toadfish boat whistle',
        'Spotted seatrout',
        'Atlantic croaker',
        'Weakfish',
        'Silver perch',
        'Red drum'
    ]

    # Extract just the fish detection columns
    df_fish = df_combined[fish_species].copy()

    # Compute community metrics (treating ordinal values as acoustic intensity)
    # 1. Species Richness: number of species detected (any value > 0)
    fish_richness = (df_fish > 0).sum(axis=1)

    # 2. Acoustic Activity: sum of ordinal values (0=none, 1=one, 2=several, 3=chorus)
    fish_activity = df_fish.sum(axis=1)

    # 3. Fish Presence: binary indicator (any fish detected?)
    fish_present = (fish_activity > 0).astype(int)

    # Create a dataframe with all metrics
    df_metrics = pd.DataFrame({
        'fish_richness': fish_richness,
        'fish_activity': fish_activity,
        'fish_present': fish_present
    })

    # Add metadata columns for reference
    df_metrics['Date'] = df_combined['Date'].values
    df_metrics['station'] = df_combined['station'].values

    # Summary statistics
    print("=" * 60)
    print("FISH COMMUNITY METRICS SUMMARY")
    print("=" * 60)
    print(f"\nSpecies included: {len(fish_species)}")
    for sp in fish_species:
        print(f"  - {sp}")

    print(f"\nDataset size: {len(df_metrics)} timesteps")
    print(f"\nMetric distributions:")
    print(df_metrics[['fish_richness', 'fish_activity', 'fish_present']].describe())

    print(f"\nFish detection rate: {(fish_present == 1).sum() / len(fish_present):.1%}")

    df_metrics
    return (df_metrics,)


@app.cell
def _(df_combined, lookup_table, np):
    # Extract just the acoustic indices
    acoustic_index_cols = [k for k, v in lookup_table.items() if v == 'acoustic index']
    df_indices = df_combined[acoustic_index_cols].copy()

    # Clean the data: replace infinities with NaN, then drop rows with NaN
    df_indices_clean = df_indices.replace([np.inf, -np.inf], np.nan).dropna()

    print(f"Original data: {len(df_indices)} rows, {len(acoustic_index_cols)} acoustic indices")
    print(f"After cleaning: {len(df_indices_clean)} rows")
    return acoustic_index_cols, df_indices_clean


@app.cell
def _(df_indices_clean, np, squareform):
    # Set correlation threshold
    CORRELATION_THRESHOLD = 0.85

    # Calculate correlation matrix
    corr_matrix = df_indices_clean.corr(method='pearson')

    # FIX: Clip correlation matrix to handle floating point precision issues
    corr_matrix_clipped = corr_matrix.abs().clip(0, 1)

    # Convert to distance matrix and handle any remaining numerical issues
    distance_matrix = 1 - corr_matrix_clipped
    distance_condensed = squareform(distance_matrix, checks=False)

    # Clip distances to ensure non-negative (floating point fix)
    distance_condensed = np.clip(distance_condensed, 0, None)
    return CORRELATION_THRESHOLD, distance_condensed


@app.cell
def _(
    CORRELATION_THRESHOLD,
    acoustic_index_cols,
    df_indices_clean,
    distance_condensed,
    hierarchy,
):
    # Use hierarchical clustering
    corr_linkage = hierarchy.ward(distance_condensed)

    # Cut the dendrogram to form clusters based on correlation threshold
    cluster_ids = hierarchy.fcluster(corr_linkage, 1 - CORRELATION_THRESHOLD, criterion='distance')

    # From each cluster, keep only the first feature (arbitrary but consistent)
    cluster_dict = {}
    for idx, cluster_id in enumerate(cluster_ids):
        if cluster_id not in cluster_dict:
            cluster_dict[cluster_id] = []
        cluster_dict[cluster_id].append(acoustic_index_cols[idx])

    # Select one feature from each cluster
    selected_indices = [indices[0] for indices in cluster_dict.values()]

    print(f"\n{'='*60}")
    print("CORRELATION-BASED FEATURE REDUCTION")
    print(f"{'='*60}")
    print(f"Correlation threshold: {CORRELATION_THRESHOLD}")
    print(f"Original indices: {len(acoustic_index_cols)}")
    print(f"Reduced indices: {len(selected_indices)}")
    print(f"Removed: {len(acoustic_index_cols) - len(selected_indices)} redundant indices")

    print(f"\nSelected indices:")
    for idx in selected_indices:
        print(f"  - {idx}")

    # Create reduced dataset
    df_indices_reduced = df_indices_clean[selected_indices]

    df_indices_reduced
    return df_indices_reduced, selected_indices


@app.cell
def _(
    RandomForestRegressor,
    StandardScaler,
    df_indices_reduced,
    df_metrics,
    pd,
    plt,
    selected_indices,
):
    # Prepare data: merge indices with fish metrics
    # Use the cleaned indices and make sure dates align
    df_analysis = df_indices_reduced.copy()
    df_analysis['fish_activity'] = df_metrics['fish_activity'].values[:len(df_indices_reduced)]
    df_analysis['fish_richness'] = df_metrics['fish_richness'].values[:len(df_indices_reduced)]
    df_analysis['fish_present'] = df_metrics['fish_present'].values[:len(df_indices_reduced)]

    # Drop any remaining NaN rows
    df_analysis = df_analysis.dropna()

    print(f"Analysis dataset: {len(df_analysis)} rows")

    # Separate predictors (X) and target (y)
    X = df_analysis[selected_indices]
    y_activity = df_analysis['fish_activity']

    # Standardize features (important for Random Forest with mixed scales)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Fit Random Forest
    # Using more trees for stable importance estimates
    rf = RandomForestRegressor(
        n_estimators=500,
        max_depth=10,
        min_samples_leaf=20,
        random_state=42,
        n_jobs=-1
    )

    print("\nFitting Random Forest (this may take a minute)...")
    rf.fit(X_scaled, y_activity)

    # Get feature importances
    importance_df = pd.DataFrame({
        'index': selected_indices,
        'importance': rf.feature_importances_
    }).sort_values('importance', ascending=False)

    print(f"\n{'='*60}")
    print("FEATURE IMPORTANCE RANKING (for fish_activity)")
    print(f"{'='*60}")
    print("\nTop 15 indices:")
    for i, row in importance_df.head(15).iterrows():
        print(f"  {row['index']:20s} {row['importance']:.4f}")

    print(f"\nR² score (training): {rf.score(X_scaled, y_activity):.3f}")
    print("(Note: This is inflated due to temporal autocorrelation)")

    # Plot top 20
    fig, ax = plt.subplots(figsize=(10, 8))
    top_20 = importance_df.head(20)
    ax.barh(range(len(top_20)), top_20['importance'])
    ax.set_yticks(range(len(top_20)))
    ax.set_yticklabels(top_20['index'])
    ax.set_xlabel('Feature Importance')
    ax.set_title('Top 20 Acoustic Indices for Predicting Fish Activity')
    ax.invert_yaxis()
    plt.tight_layout()
    plt.gca()
    return


if __name__ == "__main__":
    app.run()

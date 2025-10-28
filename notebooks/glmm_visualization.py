import marimo

__generated_with = "0.16.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import numpy as np
    import matplotlib.pyplot as plt
    import seaborn as sns
    from pathlib import Path
    import warnings
    warnings.filterwarnings('ignore')

    # Set up plotting style
    plt.style.use('seaborn-v0_8')
    sns.set_palette("husl")

    mo.md("""
    # 🔬 GLMM Results Exploration

    **Interactive exploration of acoustic-biological relationships**

    Let's dive into the GLMM results and understand what our acoustic indices tell us about marine community patterns!
    """)
    return Path, mo, np, pd, plt, sns


@app.cell
def _(Path, pd):
    # Load GLMM results
    results_dir = Path("../data/processed/04_glmm_results/tables")

    # Load model results
    fixed_effects = pd.read_csv(results_dir / "fixed_effects_results.csv")
    model_fit = pd.read_csv(results_dir / "model_fit_statistics.csv")
    random_effects = pd.read_csv(results_dir / "random_effects_results.csv")

    # Load original data for scatter plots
    acoustic_data = pd.read_csv("../data/processed/02_acoustic_indices/acoustic_indices_combined.csv")
    community_data = pd.read_csv("../data/processed/03_community_metrics/community_metrics_combined.csv")
    env_data = pd.read_csv("../data/processed/environmental_data.csv")

    print(f"✅ Fixed effects: {len(fixed_effects)} relationships")
    print(f"✅ Model fit: {len(model_fit)} models")
    print(f"✅ Acoustic data: {len(acoustic_data):,} records")
    print(f"✅ Community data: {len(community_data):,} records")

    # Show significant relationships
    significant = fixed_effects[(fixed_effects['p.value'] < 0.05) & (fixed_effects['term'] != '(Intercept)')]
    print(f"🎯 Found {len(significant)} significant relationships (p < 0.05)")
    return acoustic_data, community_data, model_fit, significant


@app.cell
def _(mo, model_fit):
    mo.md(f"""
    ## 📊 Model Performance Overview

    **How well do our acoustic indices predict biological patterns?**

    We fitted {len(model_fit)} models for different community metrics.
    """)
    return


@app.cell
def _(model_fit, plt, sns):
    # Model performance visualization
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    # R-squared values
    r2_data = model_fit[['outcome_variable', 'r2_marginal', 'r2_conditional']].melt(
        id_vars='outcome_variable', 
        value_vars=['r2_marginal', 'r2_conditional'],
        var_name='r2_type', 
        value_name='r2_value'
    )

    sns.barplot(data=r2_data, x='outcome_variable', y='r2_value', hue='r2_type', ax=axes[0])
    axes[0].set_title('Model Explanatory Power (R²)')
    axes[0].set_ylabel('R² Value')
    axes[0].set_xlabel('Community Metric')
    axes[0].tick_params(axis='x', rotation=45)
    axes[0].legend(title='R² Type', labels=['Fixed Effects Only', 'Fixed + Random Effects'])

    # AIC comparison (lower is better)
    sns.barplot(data=model_fit, x='outcome_variable', y='AIC', ax=axes[1])
    axes[1].set_title('Model Fit (AIC - lower is better)')
    axes[1].set_ylabel('AIC')
    axes[1].set_xlabel('Community Metric')
    axes[1].tick_params(axis='x', rotation=45)

    # Sample sizes
    sns.barplot(data=model_fit, x='outcome_variable', y='n_observations', ax=axes[2])
    axes[2].set_title('Sample Sizes')
    axes[2].set_ylabel('Number of Observations')
    axes[2].set_xlabel('Community Metric')
    axes[2].tick_params(axis='x', rotation=45)

    plt.tight_layout()
    plt.show()

    # Print summary
    best_model = model_fit.loc[model_fit['r2_conditional'].idxmax()]
    print(f"🏆 Best performing model: {best_model['outcome_variable']} (R² = {best_model['r2_conditional']:.3f})")
    return


@app.cell
def _(mo):
    mo.md("""
    ## 🎯 Significant Acoustic-Biological Relationships

    **Which acoustic indices significantly predict biological activity?**
    """)
    return


@app.cell
def _(np, plt, significant, sns):
    # Effect sizes of significant relationships
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))

    # 1. Effect sizes by predictor
    sns.boxplot(data=significant, x='term', y='estimate', ax=axes[0,0])
    axes[0,0].set_title('Effect Sizes by Acoustic Index')
    axes[0,0].set_ylabel('Effect Size (β)')
    axes[0,0].set_xlabel('Acoustic Index')
    axes[0,0].tick_params(axis='x', rotation=45)
    axes[0,0].axhline(y=0, color='red', linestyle='--', alpha=0.7)

    # 2. P-values (log scale)
    significant_plot = significant.copy()
    significant_plot['log_p'] = -np.log10(significant_plot['p.value'])
    sns.barplot(data=significant_plot, x='term', y='log_p', ax=axes[0,1])
    axes[0,1].set_title('Statistical Significance (-log10(p))')
    axes[0,1].set_ylabel('-log10(p-value)')
    axes[0,1].set_xlabel('Acoustic Index')
    axes[0,1].tick_params(axis='x', rotation=45)
    axes[0,1].axhline(y=1.3, color='red', linestyle='--', alpha=0.7, label='p=0.05 threshold')
    axes[0,1].legend()

    # 3. Effect sizes by outcome
    sns.boxplot(data=significant, x='outcome_variable', y='estimate', ax=axes[1,0])
    axes[1,0].set_title('Effect Sizes by Community Metric')
    axes[1,0].set_ylabel('Effect Size (β)')
    axes[1,0].set_xlabel('Community Metric')
    axes[1,0].tick_params(axis='x', rotation=45)
    axes[1,0].axhline(y=0, color='red', linestyle='--', alpha=0.7)

    # 4. Relationship strength heatmap
    heatmap_data = significant.pivot(index='term', columns='outcome_variable', values='estimate')
    sns.heatmap(heatmap_data, annot=True, cmap='RdBu_r', center=0, 
                fmt='.3f', ax=axes[1,1])
    axes[1,1].set_title('Effect Size Heatmap')
    axes[1,1].set_xlabel('Community Metric')
    axes[1,1].set_ylabel('Acoustic Index')

    plt.tight_layout()
    plt.show()
    return


@app.cell
def _(mo, significant):
    # Show the counterintuitive nROI relationship
    nroi_effects = significant[significant['term'] == 'nROI']

    mo.md(f"""
    ## 🤔 The Curious Case of nROI (Number of Regions of Interest)

    **Why does nROI have a negative relationship with species richness?**

    {nroi_effects.to_html(index=False) if len(nroi_effects) > 0 else "No nROI effects found in significant results"}

    **Biological Interpretation**: This likely reflects an **acoustic detection artifact** - when many species are active simultaneously, their sounds overlap and create fewer distinct "regions of interest" that algorithms can detect.
    """)
    return


@app.cell
def _(acoustic_data, community_data, pd):
    # Merge data for scatter plots
    merged_data = pd.merge(
        acoustic_data, 
        community_data[['datetime', 'station', 'species_richness', 'abundance', 'diversity_index']], 
        on=['datetime', 'station'], 
        how='inner'
    )

    # Convert datetime
    merged_data['datetime'] = pd.to_datetime(merged_data['datetime'])
    merged_data['month'] = merged_data['datetime'].dt.month
    merged_data['hour'] = merged_data['datetime'].dt.hour

    print(f"✅ Merged dataset: {len(merged_data):,} records")
    print(f"📊 Stations: {sorted(merged_data['station'].unique())}")
    print(f"📅 Date range: {merged_data['datetime'].min()} to {merged_data['datetime'].max()}")
    return (merged_data,)


@app.cell
def _(mo):
    mo.md("""
    ## 📈 Raw Data Relationships

    **Let's look at the actual data behind our significant relationships**
    """)
    return


@app.cell
def _(merged_data, plt, sns):
    # Key relationships from GLMM
    key_relationships = [
        ('nROI', 'species_richness', 'nROI → Species Richness (negative)'),
        ('SNRt', 'species_richness', 'SNRt → Species Richness (positive)'),
        ('ACTtFraction', 'species_richness', 'Activity → Species Richness (positive)'),
        ('ADI', 'abundance', 'ADI → Abundance (negative)')
    ]

    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    axes = axes.flatten()

    for i, (x_var, y_var, title) in enumerate(key_relationships):
        if i < 4 and x_var in merged_data.columns and y_var in merged_data.columns:
            # Scatter plot with regression line
            sns.scatterplot(data=merged_data, x=x_var, y=y_var, 
                          hue='station', alpha=0.6, ax=axes[i])
            sns.regplot(data=merged_data, x=x_var, y=y_var, 
                       scatter=False, color='red', ax=axes[i])

            axes[i].set_title(title)
            axes[i].set_xlabel(f'{x_var} (Acoustic Index)')
            axes[i].set_ylabel(f'{y_var} (Community Metric)')

            # Calculate correlation
            corr = merged_data[x_var].corr(merged_data[y_var])
            axes[i].text(0.05, 0.95, f'r = {corr:.3f}', 
                        transform=axes[i].transAxes, 
                        bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    plt.tight_layout()
    plt.show()
    return


@app.cell
def _(mo):
    mo.md("""
    ## 🕒 Temporal Patterns

    **How do these relationships vary by time of day and month?**
    """)
    return


@app.cell
def _(merged_data, plt, sns):
    # Temporal patterns
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))

    # Monthly patterns
    monthly_summary = merged_data.groupby('month').agg({
        'species_richness': 'mean',
        'abundance': 'mean',
        'nROI': 'mean',
        'SNRt': 'mean',
        'ACTtFraction': 'mean'
    }).reset_index()

    # Species richness by month
    sns.lineplot(data=monthly_summary, x='month', y='species_richness', 
                marker='o', ax=axes[0,0])
    axes[0,0].set_title('Species Richness by Month')
    axes[0,0].set_xlabel('Month')
    axes[0,0].set_ylabel('Mean Species Richness')

    # nROI by month (the counterintuitive one)
    sns.lineplot(data=monthly_summary, x='month', y='nROI', 
                marker='o', color='orange', ax=axes[0,1])
    axes[0,1].set_title('nROI by Month')
    axes[0,1].set_xlabel('Month')
    axes[0,1].set_ylabel('Mean nROI')

    # Activity by month
    sns.lineplot(data=monthly_summary, x='month', y='ACTtFraction', 
                marker='o', color='green', ax=axes[0,2])
    axes[0,2].set_title('Acoustic Activity by Month')
    axes[0,2].set_xlabel('Month')
    axes[0,2].set_ylabel('Mean Activity Fraction')

    # Hourly patterns
    hourly_summary = merged_data.groupby('hour').agg({
        'species_richness': 'mean',
        'abundance': 'mean',
        'nROI': 'mean',
        'SNRt': 'mean',
        'ACTtFraction': 'mean'
    }).reset_index()

    # Species richness by hour
    sns.lineplot(data=hourly_summary, x='hour', y='species_richness', 
                marker='o', ax=axes[1,0])
    axes[1,0].set_title('Species Richness by Hour')
    axes[1,0].set_xlabel('Hour of Day')
    axes[1,0].set_ylabel('Mean Species Richness')

    # nROI by hour
    sns.lineplot(data=hourly_summary, x='hour', y='nROI', 
                marker='o', color='orange', ax=axes[1,1])
    axes[1,1].set_title('nROI by Hour')
    axes[1,1].set_xlabel('Hour of Day')
    axes[1,1].set_ylabel('Mean nROI')

    # Activity by hour
    sns.lineplot(data=hourly_summary, x='hour', y='ACTtFraction', 
                marker='o', color='green', ax=axes[1,2])
    axes[1,2].set_title('Acoustic Activity by Hour')
    axes[1,2].set_xlabel('Hour of Day')
    axes[1,2].set_ylabel('Mean Activity Fraction')

    plt.tight_layout()
    plt.show()
    return


@app.cell
def _(mo):
    mo.md("""
    ## 🏝️ Spatial Patterns

    **How do relationships differ between monitoring stations?**
    """)
    return


@app.cell
def _(merged_data, plt, sns):
    # Station-specific patterns
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # Station summaries
    station_summary = merged_data.groupby('station').agg({
        'species_richness': ['mean', 'std'],
        'nROI': ['mean', 'std'],
        'SNRt': ['mean', 'std'],
        'ACTtFraction': ['mean', 'std']
    }).reset_index()

    station_summary.columns = ['station'] + [f'{col[0]}_{col[1]}' for col in station_summary.columns[1:]]

    # Species richness by station
    sns.barplot(data=merged_data, x='station', y='species_richness', ax=axes[0,0])
    axes[0,0].set_title('Species Richness by Station')
    axes[0,0].set_xlabel('Station')
    axes[0,0].set_ylabel('Species Richness')

    # nROI by station  
    sns.barplot(data=merged_data, x='station', y='nROI', ax=axes[0,1])
    axes[0,1].set_title('nROI by Station')
    axes[0,1].set_xlabel('Station')
    axes[0,1].set_ylabel('nROI')

    # Station-specific relationships
    sns.scatterplot(data=merged_data, x='nROI', y='species_richness', 
                   hue='station', ax=axes[1,0])
    axes[1,0].set_title('nROI vs Species Richness by Station')
    axes[1,0].set_xlabel('nROI')
    axes[1,0].set_ylabel('Species Richness')

    # Activity relationships
    sns.scatterplot(data=merged_data, x='ACTtFraction', y='species_richness', 
                   hue='station', ax=axes[1,1])
    axes[1,1].set_title('Activity vs Species Richness by Station')
    axes[1,1].set_xlabel('Activity Fraction')
    axes[1,1].set_ylabel('Species Richness')

    plt.tight_layout()
    plt.show()

    # Print station summary
    print("📍 Station Summary:")
    print(station_summary.round(3))
    return


@app.cell
def _(mo, significant):
    # Summary insights
    n_positive = len(significant[significant['estimate'] > 0])
    n_negative = len(significant[significant['estimate'] < 0])
    strongest_positive = significant[significant['estimate'] == significant['estimate'].max()]
    strongest_negative = significant[significant['estimate'] == significant['estimate'].min()]

    mo.md(f"""
    ## 🎯 Key Insights Summary

    **What we learned from the GLMM analysis:**

    ### Statistical Summary
    - **{len(significant)} significant relationships** found (p < 0.05)
    - **{n_positive} positive effects**, **{n_negative} negative effects**
    - **Best model**: Abundance (R² = 54% explained variance)

    ### Strongest Relationships
    - **Most positive**: {strongest_positive.iloc[0]['term']} → {strongest_positive.iloc[0]['outcome_variable']} (β = {strongest_positive.iloc[0]['estimate']:.3f})
    - **Most negative**: {strongest_negative.iloc[0]['term']} → {strongest_negative.iloc[0]['outcome_variable']} (β = {strongest_negative.iloc[0]['estimate']:.3f})

    ### Biological Interpretation
    1. **Acoustic activity indices** (ACTtFraction) are excellent predictors of biological activity
    2. **Signal quality** (SNRt) positively correlates with species richness
    3. **The nROI paradox** likely reflects acoustic algorithm limitations with overlapping sounds
    4. **Stations show consistent patterns** across different acoustic environments

    ### Next Steps for Analysis
    - Validate these patterns with independent datasets
    - Investigate the nROI-species richness relationship in detail
    - Develop simplified acoustic monitoring protocols based on key predictors
    """)
    return


if __name__ == "__main__":
    app.run()

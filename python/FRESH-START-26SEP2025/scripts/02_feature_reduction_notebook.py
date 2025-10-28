import marimo

__generated_with = "0.16.0"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        r"""
    # 02 Feature Reduction
    ## Reduce total # of indices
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
    from pathlib import Path
    from datetime import datetime

    # Statistical analysis imports
    from scipy import stats
    from scipy.cluster.hierarchy import dendrogram, linkage, fcluster
    from scipy.spatial.distance import squareform
    from sklearn.preprocessing import StandardScaler
    from statsmodels.stats.outliers_influence import variance_inflation_factor
    from sklearn.metrics import silhouette_score
    from sklearn.decomposition import PCA


    from helper_functions import find_project_root
    return find_project_root, json, mo, np, pd, plt, sns


@app.cell
def _(find_project_root):
    # Set up paths using standard pattern
    PROJECT_ROOT = find_project_root()
    DATA_ROOT = PROJECT_ROOT / "data"
    INPUT_DIR = DATA_ROOT / "processed"  # Main project processed folder
    OUTPUT_DIR = DATA_ROOT / "processed"  # Main project processed folder
    FIGURE_DIR = DATA_ROOT / "processed" / "fresh_start_figures"  # Figures subfolder

    print("="*60)
    print("PROJECT PATHS")
    print("="*60)
    print(f"Project root: {PROJECT_ROOT}")
    print(f"Input directory: {INPUT_DIR}")
    print(f"Output directory: {OUTPUT_DIR}")
    print(f"Figure directory: {FIGURE_DIR}")
    print()
    return INPUT_DIR, OUTPUT_DIR


@app.cell
def _():
    # Analysis parameters
    CORRELATION_THRESHOLD = 0.85  # Remove indices with correlation above this
    return (CORRELATION_THRESHOLD,)


@app.cell
def _(INPUT_DIR, pd):
    # Load the aligned dataset
    input_file = INPUT_DIR / "aligned_dataset_2021.parquet"
    df = pd.read_parquet(input_file)
    df
    return (df,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        rf"""
    ## Identify data by column

    The columns of df are identified as either metadata, detections (from manual detection data), acoustic indices, environmental, or RMS SPL. Some columns were not included in any category because they were repeated or unnecessary for this analysis.
    """
    )
    return


@app.cell
def split_data(df):
    metadata_columns = ['Date', 'Deployment ID', 'station']
    df_metadata = df[metadata_columns]

    detection_columns = [
        'Bottlenose dolphin whistles', 'Bottlenose dolphin burst pulses', 'Black drum', 'Bottlenose dolphin echolocation',
        'Oyster toadfish grunt', 'Vessel', 'Unknown biological', 'Unknown anthropogenic', 'Oyster toadfish boat whistle', 
        'Spotted seatrout', 'Atlantic croaker', 'Weakfish', 'Silver perch', 'Red drum']
    df_detections = df[detection_columns]

    acoustic_index_cols = ['ZCR',
           'MEANt', 'VARt', 'SKEWt', 'KURTt', 'LEQt', 'BGNt', 'SNRt', 'MED', 'Ht',
           'ACTtFraction', 'ACTtCount', 'ACTtMean', 'EVNtFraction', 'EVNtMean',
               'EVNtCount', 'MEANf', 'VARf', 'SKEWf', 'KURTf', 'NBPEAKS', 'LEQf',
           'ENRf', 'BGNf', 'SNRf', 'Hf', 'EAS', 'ECU', 'ECV', 'EPS', 'EPS_KURT',
           'EPS_SKEW', 'ACI', 'NDSI', 'rBA', 'AnthroEnergy',
           'BioEnergy', 'BI', 'ROU', 'ADI', 'AEI', 'LFC', 'MFC', 'HFC',
           'ACTspFract', 'ACTspCount', 'ACTspMean', 'EVNspFract', 'EVNspMean',
           'EVNspCount', 'TFSD', 'H_Havrda', 'H_Renyi', 'H_pairedShannon',
           'H_gamma', 'H_GiniSimpson', 'RAOQ', 'AGI', 'nROI', 'aROI']
    df_indices = df[acoustic_index_cols]

    environmental_columns = ['Water temp (°C)', 'Water depth (m)']
    df_env = df[environmental_columns]

    spl_columns = ['spl_broadband_1_40000_hz', 'spl_low_50_1200_hz', 'spl_high_7000_40000_hz']
    df_spl = df[spl_columns]
    return (
        acoustic_index_cols,
        detection_columns,
        df_detections,
        df_env,
        df_indices,
        df_metadata,
        df_spl,
        environmental_columns,
        metadata_columns,
        spl_columns,
    )


@app.cell
def _(
    acoustic_index_cols,
    detection_columns,
    df_detections,
    df_env,
    df_indices,
    df_metadata,
    df_spl,
    environmental_columns,
    metadata_columns,
    pd,
    spl_columns,
):
    # Concatenate all the dataframes horizontally
    df_combined = pd.concat([df_metadata, df_indices, df_detections, df_env, df_spl], axis=1)

    # Create a lookup table for column data types
    lookup_table = {
        **{col: 'metadata' for col in metadata_columns},
        **{col: 'acoustic index' for col in acoustic_index_cols},
        **{col: 'detection' for col in detection_columns},
        **{col: 'environmental' for col in environmental_columns},
        **{col: 'spl' for col in spl_columns}
    }

    # Display the lookup table
    print(lookup_table)

    # Display the combined dataframe
    print(df_combined.columns)
    return df_combined, lookup_table


@app.cell
def _(OUTPUT_DIR, df_combined, json, lookup_table):
    # Save tidied outputs

    # Define the output file paths
    lookup_table_file = OUTPUT_DIR / "lookup_table.json"
    df_combined_file = OUTPUT_DIR / "df_combined.parquet"

    # Save the lookup table as a JSON file
    with open(lookup_table_file, 'w') as f:
        json.dump(lookup_table, f, indent=4)

    # Save the combined dataframe as a Parquet file
    df_combined.to_parquet(df_combined_file)

    print(f"Lookup table saved to: {lookup_table_file}")
    print(f"Combined dataframe saved to: {df_combined_file}")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""## Correlation analysis""")
    return


@app.cell
def correlation_data_prep(df_indices, np):
    # Replace infinite values with NaN
    df_indices_cleaned = df_indices.replace([np.inf, -np.inf], np.nan)
    df_indices_cleaned = df_indices_cleaned.dropna()

    # Step 2: Remove NaN and constant columns
    df_indices_no_nans = df_indices_cleaned.dropna(axis=1, how='all')
    df_indices_no_nans = df_indices_no_nans.loc[:, df_indices_no_nans.var() > 0]

    # Compute the correlation
    corr_matrix = df_indices_no_nans.corr()
    return (corr_matrix,)


@app.cell
def _(corr_matrix, plt, sns):
    # Plot the correlation matrix
    plt.figure(figsize=(12, 10))
    sns.heatmap(corr_matrix, annot=False, cmap='coolwarm', center=0, square=True, linewidths=0.5)
    plt.title('Correlation Matrix of Acoustic Indices')
    plt.tight_layout()

    plt.gca()
    return


@app.cell
def correlation_computation(CORRELATION_THRESHOLD, corr_matrix):
    # Stack the absolute correlations and reset index
    high_corr_pairs = corr_matrix.abs().stack().reset_index()

    # Rename columns for clarity
    high_corr_pairs.columns = ['Feature 1', 'Feature 2', 'Correlation']

    # Filter to ensure Feature 1 is less than Feature 2 to avoid duplicate pairs (and self-correlations)
    high_corr_pairs = high_corr_pairs[high_corr_pairs['Feature 1'] < high_corr_pairs['Feature 2']]

    # Only keep pairs with correlation greater than the defined threshold
    high_corr_pairs = high_corr_pairs[(high_corr_pairs['Correlation'] > CORRELATION_THRESHOLD)]

    # Sort by correlation in descending order for better analysis
    high_corr_pairs = high_corr_pairs.sort_values(by='Correlation', ascending=False).reset_index(drop=True)

    # Display the unique high correlation pairs
    high_corr_pairs
    return


if __name__ == "__main__":
    app.run()

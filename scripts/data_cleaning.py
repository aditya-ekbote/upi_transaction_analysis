"""
Data Cleaning Module for UPI Transaction Analysis

This module contains functions for cleaning and preprocessing UPI transaction data,
including duplicate removal, timestamp parsing, and feature engineering.
"""

import pandas as pd
import numpy as np
import os
from pathlib import Path


def load_raw_data(file_path):
    """
    Load raw UPI transaction data from CSV file.

    Args:
        file_path (str): Path to the raw data CSV file

    Returns:
        pd.DataFrame: Loaded raw dataframe
    """
    try:
        df = pd.read_csv(file_path)
        print(f"Loaded dataset with shape: {df.shape}")
        return df
    except Exception as e:
        raise Exception(f"Error loading data: {e}")


def remove_duplicates(df):
    """
    Remove duplicate rows from the dataset.

    Args:
        df (pd.DataFrame): Input dataframe

    Returns:
        pd.DataFrame: Dataframe with duplicates removed
    """
    initial_rows = df.shape[0]
    df = df.drop_duplicates()
    removed_rows = initial_rows - df.shape[0]
    print(f"Removed {removed_rows} duplicate rows")
    return df


def parse_timestamps(df, timestamp_col='timestamp'):
    """
    Parse timestamp column and handle invalid entries.

    Args:
        df (pd.DataFrame): Input dataframe
        timestamp_col (str): Name of timestamp column

    Returns:
        pd.DataFrame: Dataframe with parsed timestamps
    """
    print("Parsing timestamps...")
    df[timestamp_col] = pd.to_datetime(df[timestamp_col], errors='coerce')

    null_timestamps = df[timestamp_col].isnull().sum()
    print(f"Found {null_timestamps} null timestamps")

    if null_timestamps > 0:
        print("Removing all rows with invalid timestamps")
        df = df.dropna(subset=[timestamp_col])

    return df


def remove_invalid_transactions(df, amount_col='amount (INR)'):
    """
    Remove transactions with invalid amounts (non-positive).

    Args:
        df (pd.DataFrame): Input dataframe
        amount_col (str): Name of amount column

    Returns:
        pd.DataFrame: Dataframe with invalid transactions removed
    """
    print("Removing invalid transactions (amount <= 0)")
    initial_rows = df.shape[0]
    df = df[df[amount_col] > 0]
    removed_rows = initial_rows - df.shape[0]
    print(f"Removed {removed_rows} invalid transaction rows")
    return df


def add_temporal_features(df, timestamp_col='timestamp'):
    """
    Add temporal features extracted from timestamp.

    Args:
        df (pd.DataFrame): Input dataframe
        timestamp_col (str): Name of timestamp column

    Returns:
        pd.DataFrame: Dataframe with additional temporal columns
    """
    print("Adding temporal features...")

    df['hour_of_day'] = df[timestamp_col].dt.hour
    df['day'] = df[timestamp_col].dt.day
    df['weekday'] = df[timestamp_col].dt.day_name()
    df['month'] = df[timestamp_col].dt.month

    # Peak hour indicator (9 AM to 9 PM)
    df['is_peak_hour'] = df['hour_of_day'].apply(lambda x: 1 if 9 <= x <= 21 else 0)

    return df


def add_transaction_flags(df, amount_col='amount (INR)', high_value_percentile=99.9):
    """
    Add transaction flags based on amount thresholds.

    Args:
        df (pd.DataFrame): Input dataframe
        amount_col (str): Name of amount column
        high_value_percentile (float): Percentile threshold for high-value flag

    Returns:
        pd.DataFrame: Dataframe with transaction flags
    """
    print(f"Adding transaction flags (high-value threshold: {high_value_percentile}th percentile)")

    # High value transaction flag
    high_value_threshold = df[amount_col].quantile(high_value_percentile / 100)
    print(f"High-value threshold: ₹{high_value_threshold:.2f}")
    df['is_high_value'] = (df[amount_col] > high_value_threshold).astype(int)

    # Ensure fraud_flag is boolean
    if 'fraud_flag' in df.columns:
        df['fraud_flag'] = df['fraud_flag'].astype(bool)

    return df


def create_output_directory():
    """Create output directory structure if it doesn't exist."""
    output_dir = Path("../outputs/figures")
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"Created output directory: {output_dir}")


def clean_data_pipeline(raw_data_path, cleaned_data_path=None):
    """
    Complete data cleaning pipeline.

    Args:
        raw_data_path (str): Path to raw data file
        cleaned_data_path (str): Path to save cleaned data (optional)

    Returns:
        pd.DataFrame: Cleaned dataframe
    """
    print("Starting data cleaning pipeline...")

    # Load data
    df = load_raw_data(raw_data_path)

    # Cleaning steps
    df = remove_duplicates(df)
    df = parse_timestamps(df)
    df = remove_invalid_transactions(df)

    # Feature engineering
    df = add_temporal_features(df)
    df = add_transaction_flags(df)

    print(f"Cleaning completed. Final dataset shape: {df.shape}")

    # Save cleaned data if path provided
    if cleaned_data_path:
        df.to_csv(cleaned_data_path, index=False)
        print(f"Cleaned data saved to: {cleaned_data_path}")

    return df


if __name__ == "__main__":
    # Configuration
    raw_data_path = "../data/upi_transactions_2024.csv"
    cleaned_data_path = "../data/upi_cleaned_advanced.csv"

    # Run cleaning pipeline
    create_output_directory()
    clean_data_pipeline(raw_data_path, cleaned_data_path)

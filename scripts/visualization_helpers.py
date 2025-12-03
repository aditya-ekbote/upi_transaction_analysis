"""
Visualization Helper Functions for UPI Transaction Analysis

This module contains reusable functions for creating professional visualizations
used throughout the analysis, with consistent styling and automated saving.
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from pathlib import Path
import numpy as np


def set_plot_style():
    """
    Set consistent matplotlib and seaborn styling for all plots.
    """
    plt.style.use('default')  # Reset to default
    sns.set_palette("husl")
    plt.rcParams['figure.figsize'] = (12, 8)
    plt.rcParams['figure.dpi'] = 100
    plt.rcParams['font.size'] = 10
    plt.rcParams['axes.labelsize'] = 11
    plt.rcParams['axes.titlesize'] = 12
    plt.rcParams['xtick.labelsize'] = 10
    plt.rcParams['ytick.labelsize'] = 10


def save_plot(filename, output_dir="../outputs/figures/", dpi=300, bbox_inches='tight'):
    """
    Save the current plot with consistent naming and quality.

    Args:
        filename (str): Name of the file (without extension)
        output_dir (str): Directory to save plots
        dpi (int): Resolution for saved images
        bbox_inches (str): Bounding box setting for tight layout
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    filepath = output_path / f"{filename}.png"
    plt.savefig(filepath, dpi=dpi, bbox_inches=bbox_inches)
    print(f"Plot saved: {filepath}")


def plot_hourly_transactions(df, save=False):
    """
    Create countplot of transactions by hour of day.

    Args:
        df (pd.DataFrame): Cleaned dataframe
        save (bool): Whether to save the plot
    """
    set_plot_style()

    plt.figure(figsize=(14, 8))
    ax = sns.countplot(data=df, x='hour_of_day', color='#2E86C1')

    plt.title('Hourly Transaction Distribution', fontsize=14, fontweight='bold', pad=20)
    plt.xlabel('Hour of Day (0-23)', fontsize=12)
    plt.ylabel('Number of Transactions', fontsize=12)

    # Add value labels on bars
    for p in ax.patches:
        ax.annotate(f'{int(p.get_height()):,}',
                   (p.get_x() + p.get_width() / 2., p.get_height()),
                   ha='center', va='bottom', fontsize=9)

    plt.xticks(range(0, 24))
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()

    if save:
        save_plot('hourly_transactions')

    return ax


def plot_weekday_transactions(df, save=False):
    """
    Create countplot of transactions by weekday.

    Args:
        df (pd.DataFrame): Cleaned dataframe
        save (bool): Whether to save the plot
    """
    weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday',
                     'Friday', 'Saturday', 'Sunday']

    set_plot_style()
    plt.figure(figsize=(12, 8))

    ax = sns.countplot(data=df, x='weekday', order=weekday_order, color='#28B463')

    plt.title('Weekly Transaction Distribution', fontsize=14, fontweight='bold', pad=20)
    plt.xlabel('Weekday', fontsize=12)
    plt.ylabel('Number of Transactions', fontsize=12)
    plt.xticks(rotation=45)

    # Add value labels
    for p in ax.patches:
        ax.annotate(f'{int(p.get_height()):,}',
                   (p.get_x() + p.get_width() / 2., p.get_height()),
                   ha='center', va='bottom', fontsize=9)

    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()

    if save:
        save_plot('weekday_transactions')

    return ax


def plot_monthly_trend(df, save=False):
    """
    Create line plot of total transaction amount by month.

    Args:
        df (pd.DataFrame): Cleaned dataframe
        save (bool): Whether to save the plot
    """
    monthly_data = df.groupby('month')['amount (INR)'].sum().reset_index()

    set_plot_style()
    plt.figure(figsize=(12, 8))

    ax = sns.lineplot(data=monthly_data, x='month', y='amount (INR)',
                     marker='o', markersize=8, linewidth=2, color='#E74C3C')

    plt.title('Monthly Transaction Volume Trend', fontsize=14, fontweight='bold', pad=20)
    plt.xlabel('Month', fontsize=12)
    plt.ylabel('Total Transaction Amount (INR)', fontsize=12)

    # Format y-axis labels
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:,}'))

    # Add value labels
    for i, row in monthly_data.iterrows():
        ax.annotate(f'₹{row["amount (INR)"]:,}',
                   (row['month'], row['amount (INR)']),
                   xytext=(0, 5), textcoords='offset points',
                   ha='center', va='bottom', fontsize=9)

    plt.xticks(range(1, 13))
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()

    if save:
        save_plot('monthly_trend')

    return ax


def plot_fraud_by_hour(df, save=False):
    """
    Create bar plot of fraud rate by hour.

    Args:
        df (pd.DataFrame): Cleaned dataframe
        save (bool): Whether to save the plot
    """
    fraud_by_hour = df.groupby('hour_of_day')['fraud_flag'].mean() * 100

    set_plot_style()
    plt.figure(figsize=(14, 8))

    ax = fraud_by_hour.plot(kind='bar', color='#8E44AD', width=0.8)

    plt.title('Fraud Rate by Hour of Day', fontsize=14, fontweight='bold', pad=20)
    plt.xlabel('Hour of Day (0-23)', fontsize=12)
    plt.ylabel('Fraud Rate (%)', fontsize=12)

    # Add value labels
    for p in ax.patches:
        ax.annotate(f'{p.get_height():.1f}%',
                   (p.get_x() + p.get_width() / 2., p.get_height()),
                   ha='center', va='bottom', fontsize=8)

    plt.xticks(range(0, 24))
    plt.ylim(0, max(fraud_by_hour) * 1.2)
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()

    if save:
        save_plot('fraud_by_hour')

    return ax


def plot_transaction_heatmap(df, save=False):
    """
    Create heatmap of transaction counts by weekday and hour.

    Args:
        df (pd.DataFrame): Cleaned dataframe
        save (bool): Whether to save the plot
    """
    pivot = df.pivot_table(index='weekday', columns='hour_of_day',
                          values='amount (INR)', aggfunc='count')

    weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday',
                     'Friday', 'Saturday', 'Sunday']
    pivot = pivot.reindex(weekday_order)

    set_plot_style()
    plt.figure(figsize=(16, 8))

    ax = sns.heatmap(pivot, cmap="YlOrRd", annot=False, fmt='.0f',
                    cbar_kws={'label': 'Number of Transactions'})

    plt.title('Transaction Heatmap: Weekday vs Hour', fontsize=14, fontweight='bold', pad=20)
    plt.xlabel('Hour of Day', fontsize=12)
    plt.ylabel('Weekday', fontsize=12)

    plt.tight_layout()

    if save:
        save_plot('transaction_heatmap')

    return ax


def plot_fraud_device_comparison(df, save=False):
    """
    Create comparison plots of fraud rates by device type.

    Args:
        df (pd.DataFrame): Cleaned dataframe
        save (bool): Whether to save the plot
    """
    fraud_rate_by_device = df.groupby('device_type')['fraud_flag'].mean().sort_values(ascending=False) * 100

    set_plot_style()

    # Bar plot
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))

    # Bar chart
    fraud_rate_by_device.plot(kind='bar', ax=ax1, color='#E67E22')
    ax1.set_title('Fraud Rate by Device Type', fontsize=14, fontweight='bold', pad=20)
    ax1.set_xlabel('Device Type', fontsize=12)
    ax1.set_ylabel('Fraud Rate (%)', fontsize=12)
    ax1.tick_params(axis='x', rotation=45)

    # Add value labels
    for p in ax1.patches:
        ax1.annotate(f'{p.get_height():.1f}%',
                    (p.get_x() + p.get_width() / 2., p.get_height()),
                    ha='center', va='bottom', fontsize=10)

    # Pie chart
    wedges, texts, autotexts = ax2.pie(fraud_rate_by_device,
                                      labels=None,
                                      autopct='%1.1f%%',
                                      startangle=140,
                                      wedgeprops={'edgecolor': 'black', 'linewidth': 1})

    ax2.set_title('Fraud Rate Distribution by Device', fontsize=14, fontweight='bold', pad=20)
    ax2.legend(wedges, fraud_rate_by_device.index,
              title="Device Type", loc="center left", bbox_to_anchor=(1, 0, 0.5, 1))

    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()

    if save:
        save_plot('fraud_device_comparison')

    return fig


def plot_top_merchant_categories(df, by='volume', top_n=10, save=False):
    """
    Create plot of top merchant categories by volume or revenue.

    Args:
        df (pd.DataFrame): Cleaned dataframe
        by (str): 'volume' or 'revenue'
        top_n (int): Number of top categories to show
        save (bool): Whether to save the plot
    """
    if by == 'volume':
        data = df['merchant_category'].value_counts().head(top_n)
        ylabel = 'Transaction Count'
        title = f'Top {top_n} Merchant Categories by Volume'
        filename = 'top_merchants_volume'
        color = '#3498DB'
        formatter = lambda x, p: f'{x:,}'
    else:  # revenue
        data = df.groupby('merchant_category')['amount (INR)'].sum().nlargest(top_n)
        ylabel = 'Total Amount (INR)'
        title = f'Top {top_n} Merchant Categories by Revenue'
        filename = 'top_merchants_revenue'
        color = '#9B59B6'
        formatter = lambda x, p: f'₹{x:,.0f}'

    set_plot_style()
    plt.figure(figsize=(12, 8))

    ax = sns.barplot(x=data.values, y=data.index, palette="viridis")

    plt.title(title, fontsize=14, fontweight='bold', pad=20)
    plt.xlabel(ylabel, fontsize=12)
    plt.ylabel('Merchant Category', fontsize=12)

    # Add value labels
    for i, v in enumerate(data.values):
        ax.text(v + max(data.values) * 0.01, i,
               f'{v:,}' if by == 'volume' else f'₹{v:,.0f}',
               va='center', fontsize=9)

    plt.grid(axis='x', alpha=0.3)
    plt.tight_layout()

    if save:
        save_plot(f'top_merchants_{by}')

    return ax


if __name__ == "__main__":
    # Test functions with sample data
    print("Import visualization helpers successfully!")
    print("Functions available:")
    print("- set_plot_style()")
    print("- save_plot()")
    print("- plot_hourly_transactions()")
    print("- plot_weekday_transactions()")
    print("- plot_monthly_trend()")
    print("- plot_fraud_by_hour()")
    print("- plot_transaction_heatmap()")
    print("- plot_fraud_device_comparison()")
    print("- plot_top_merchant_categories()")

"""
Generate all visualisation plots for the Automobile Dataset EDA report.
Saves PNG files into a 'plots/' directory for embedding into the PDF.
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

# ── Configuration ────────────────────────────────────────────────────
PLOT_DIR = "plots"
DATA_FILE = "automobile.txt"

# Colour palette (refined teal-blue / midnight scheme)
MIDNIGHT = "#2C3E50"
TEAL = "#4A90A4"
SOFT_TEAL_TINT = "#EDF5F7"
DUSTY_ROSE = "#C9897B"
PRIMARY = MIDNIGHT         # dominant bar/surface colour
SECONDARY = TEAL           # accent / secondary bars
GREY_TEXT = "#555555"

os.makedirs(PLOT_DIR, exist_ok=True)

# Set global Matplotlib defaults
plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": MIDNIGHT,
    "axes.labelcolor": MIDNIGHT,
    "xtick.color": MIDNIGHT,
    "ytick.color": MIDNIGHT,
    "text.color": MIDNIGHT,
    "font.family": "sans-serif",
    "font.size": 10,
})


# ── Load & Clean Data ────────────────────────────────────────────────
def load_clean_data(path: str) -> pd.DataFrame:
    """Load the automobile dataset and apply all cleaning steps."""
    df = pd.read_csv(path)

    # Drop unnecessary columns
    df = df.drop(columns=["normalized-losses", "symboling"])

    # Replace '?' with NaN and drop incomplete rows
    df = df.replace("?", np.nan)
    df = df.dropna()

    # Convert string-numeric columns to proper types
    for col in ["bore", "stroke"]:
        df[col] = pd.to_numeric(df[col]).astype(float)
    for col in ["horsepower", "peak-rpm", "price"]:
        df[col] = pd.to_numeric(df[col]).astype(np.int64)

    return df


# ── Plot Functions ───────────────────────────────────────────────────

def plot_price_distribution(df: pd.DataFrame) -> None:
    """Plot 1: Histogram of automobile prices."""
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.hist(df["price"], bins=20, color=PRIMARY, edgecolor="white",
            alpha=0.9)
    ax.axvline(df["price"].mean(), color=SECONDARY, linestyle="--",
               linewidth=1.4,
               label=f"Mean: ${df['price'].mean():,.0f}")
    ax.axvline(df["price"].median(), color=DUSTY_ROSE, linestyle="--",
               linewidth=1.4,
               label=f"Median: ${df['price'].median():,.0f}")
    ax.set_xlabel("Price ($)")
    ax.set_ylabel("Frequency")
    ax.set_title("Distribution of Automobile Prices", fontweight="bold")
    ax.legend(framealpha=0.9)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOT_DIR, "01_price_distribution.png"), dpi=170,
                bbox_inches="tight")
    plt.close()


def plot_expensive_vs_cheap(df: pd.DataFrame) -> None:
    """Plot 2: Fuel economy — most expensive vs cheapest cars."""
    top5 = df.nlargest(5, "price")
    bot5 = df.nsmallest(5, "price")

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2))
    x = np.arange(5)
    w = 0.35

    for ax, subset, title in [
        (axes[0], top5, "5 Most Expensive Cars — Fuel Economy"),
        (axes[1], bot5, "5 Cheapest Cars — Fuel Economy"),
    ]:
        labels = [f"{r['make'].title()}\n${r['price']:,}"
                  for _, r in subset.iterrows()]
        ax.bar(x - w / 2, subset["city-mpg"].values, w,
               label="City MPG", color=PRIMARY)
        ax.bar(x + w / 2, subset["highway-mpg"].values, w,
               label="Highway MPG", color=SECONDARY)
        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=8)
        ax.set_ylabel("Miles Per Gallon")
        ax.set_title(title, fontweight="bold")
        ax.legend(framealpha=0.9)

    plt.tight_layout()
    plt.savefig(os.path.join(PLOT_DIR, "02_expensive_vs_cheap.png"), dpi=170,
                bbox_inches="tight")
    plt.close()


def plot_avg_mpg_by_make(df: pd.DataFrame) -> None:
    """Plot 3: Average highway MPG per manufacturer (horizontal bar)."""
    avg_mpg = df.groupby("make")["highway-mpg"].mean().sort_values()

    fig, ax = plt.subplots(figsize=(10, 7))
    colours = [SECONDARY if v >= avg_mpg.median() else PRIMARY
               for v in avg_mpg.values]
    bars = ax.barh(avg_mpg.index.str.title(), avg_mpg.values, color=colours)
    ax.set_xlabel("Average Highway MPG")
    ax.set_title("Average Highway Fuel Efficiency by Manufacturer",
                 fontweight="bold")
    for bar, val in zip(bars, avg_mpg.values):
        ax.text(val + 0.3, bar.get_y() + bar.get_height() / 2, f"{val:.1f}",
                va="center", fontsize=8, color=GREY_TEXT)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOT_DIR, "03_avg_mpg_by_make.png"), dpi=170,
                bbox_inches="tight")
    plt.close()


def plot_largest_engines(df: pd.DataFrame) -> None:
    """Plot 4: Top 10 vehicles by engine size."""
    top_eng = df.nlargest(10, "engine-size")[
        ["make", "engine-size", "horsepower", "price"]
    ]

    fig, ax = plt.subplots(figsize=(10, 5))
    labels = [r["make"].title() for _, r in top_eng.iterrows()]
    bars = ax.bar(range(len(top_eng)), top_eng["engine-size"].values,
                  color=PRIMARY, edgecolor="white")
    ax.set_xticks(range(len(top_eng)))
    ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=9)
    ax.set_ylabel("Engine Size (cubic inches)")
    ax.set_title("Top 10 Vehicles by Engine Size", fontweight="bold")
    for bar, val in zip(bars, top_eng["engine-size"].values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 2,
                str(val), ha="center", fontsize=8, color=GREY_TEXT)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOT_DIR, "04_largest_engines.png"), dpi=170,
                bbox_inches="tight")
    plt.close()


def plot_models_per_make(df: pd.DataFrame) -> None:
    """Plot 5: Number of car models per manufacturer."""
    counts = df["make"].value_counts()

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(counts.index.str.title(), counts.values,
                  color=SECONDARY, edgecolor="white")
    # Highlight the leader
    bars[0].set_color(PRIMARY)
    ax.set_ylabel("Number of Models")
    ax.set_title("Number of Car Models per Manufacturer in Dataset",
                 fontweight="bold")
    ax.set_xticklabels(counts.index.str.title(), rotation=45, ha="right",
                       fontsize=9)
    for bar, val in zip(bars, counts.values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                str(val), ha="center", fontsize=8, color=GREY_TEXT)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOT_DIR, "05_models_per_make.png"), dpi=170,
                bbox_inches="tight")
    plt.close()


def plot_body_style_pie(df: pd.DataFrame) -> None:
    """Plot 6: Pie chart of body style distribution."""
    body = df["body-style"].value_counts()
    palette = [MIDNIGHT, TEAL, DUSTY_ROSE, "#A8CBDB", "#E8C8A0"]

    fig, ax = plt.subplots(figsize=(7, 7))
    wedges, texts, autotexts = ax.pie(
        body.values, labels=body.index.str.title(), autopct="%1.1f%%",
        colors=palette[:len(body)], startangle=140,
        textprops={"fontsize": 10},
    )
    for at in autotexts:
        at.set_color("white")
        at.set_fontweight("bold")
        at.set_fontsize(9)
    ax.set_title("Distribution of Body Styles", fontweight="bold", pad=20)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOT_DIR, "06_body_style_pie.png"), dpi=170,
                bbox_inches="tight")
    plt.close()


def plot_engine_vs_price(df: pd.DataFrame) -> None:
    """Plot 7: Scatter plot of engine size vs price, coloured by HP."""
    fig, ax = plt.subplots(figsize=(10, 6))
    sc = ax.scatter(df["engine-size"], df["price"], c=df["horsepower"],
                    cmap="YlGnBu", alpha=0.8, edgecolors=MIDNIGHT,
                    linewidth=0.4, s=55)
    cbar = plt.colorbar(sc, label="Horsepower")
    ax.set_xlabel("Engine Size (cubic inches)")
    ax.set_ylabel("Price ($)")
    ax.set_title("Engine Size vs Price (coloured by Horsepower)",
                 fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(PLOT_DIR, "07_engine_vs_price.png"), dpi=170,
                bbox_inches="tight")
    plt.close()


def plot_correlation_heatmap(df: pd.DataFrame) -> None:
    """Plot 8: Correlation heatmap of numerical features."""
    num_cols = [
        "wheel-base", "length", "width", "height", "curb-weight",
        "engine-size", "bore", "stroke", "compression-ratio", "horsepower",
        "peak-rpm", "city-mpg", "highway-mpg", "price",
    ]
    corr = df[num_cols].corr()

    fig, ax = plt.subplots(figsize=(12, 9))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="YlGnBu", center=0, ax=ax,
                xticklabels=num_cols, yticklabels=num_cols,
                annot_kws={"size": 7}, linewidths=0.3, linecolor="white")
    ax.set_title("Correlation Heatmap of Numerical Features",
                 fontweight="bold", pad=14)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOT_DIR, "08_correlation_heatmap.png"), dpi=170,
                bbox_inches="tight")
    plt.close()


# ── Main ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Loading and cleaning data…")
    df = load_clean_data(DATA_FILE)
    print(f"  Clean dataset: {df.shape[0]} rows × {df.shape[1]} columns")

    print("Generating plots…")
    plot_price_distribution(df)
    print("  ✓ 01_price_distribution.png")

    plot_expensive_vs_cheap(df)
    print("  ✓ 02_expensive_vs_cheap.png")

    plot_avg_mpg_by_make(df)
    print("  ✓ 03_avg_mpg_by_make.png")

    plot_largest_engines(df)
    print("  ✓ 04_largest_engines.png")

    plot_models_per_make(df)
    print("  ✓ 05_models_per_make.png")

    plot_body_style_pie(df)
    print("  ✓ 06_body_style_pie.png")

    plot_engine_vs_price(df)
    print("  ✓ 07_engine_vs_price.png")

    plot_correlation_heatmap(df)
    print("  ✓ 08_correlation_heatmap.png")

    print(f"\nAll plots saved to '{PLOT_DIR}/'")

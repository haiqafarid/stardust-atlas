"""
charts.py
=========
Visualization functions for the Stardust Atlas dashboard.

Every function takes a cleaned DataFrame (from filters.load_data) and returns a
Matplotlib Figure, so the same code renders in Streamlit, a notebook, or a PNG.

Visual identity: a monochrome (grayscale) theme with a single gold accent, so
the dashboard reads as one cohesive, distinctive design. Each chart has a title,
labeled axes, and a legend where applicable.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # safe default; Streamlit overrides as needed
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import seaborn as sns

# --- Monochrome + single-accent theme ----------------------------------------
BG = "#0f1216"
PANEL = "#0f1216"
FG = "#e8eaed"
GRID = "#2a2e35"
ACCENT = "#e0a82e"            # the one accent (gold)
# Graduated grayscale ramp for categorical groups (light -> dark, all readable
# on the near-black background).
GRAYS = ["#e3e6ea", "#b4b9c0", "#868c95", "#5b616a", "#3c414a"]
# Sequential gray -> accent map for continuous color (heatmap, bubble color).
MONO_ACCENT = LinearSegmentedColormap.from_list("mono_accent", ["#2a2e35", ACCENT])

# Major Kirkwood gaps (mean-motion resonances with Jupiter), AU -> label.
KIRKWOOD_GAPS = [(2.50, "3:1"), (2.82, "5:2"), (2.95, "7:3"), (3.27, "2:1")]

sns.set_theme(style="darkgrid")


def _base(figsize=(7, 4.2)):
    fig, ax = plt.subplots(figsize=figsize)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(PANEL)
    for spine in ax.spines.values():
        spine.set_color(GRID)
    ax.tick_params(colors=FG, labelsize=9)
    ax.xaxis.label.set_color(FG)
    ax.yaxis.label.set_color(FG)
    ax.title.set_color(FG)
    ax.grid(color=GRID, linewidth=0.6, alpha=0.6)
    return fig, ax


def _title(ax, text):
    ax.set_title(text, fontsize=13, fontweight="bold", pad=12, color=FG)


def _legend(ax, **kw):
    return ax.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=FG, fontsize=8, **kw)


def _empty(msg="No data for the current filters"):
    fig, ax = _base()
    ax.text(0.5, 0.5, msg, ha="center", va="center", color=FG, fontsize=12)
    ax.set_axis_off()
    return fig


def _grays(n):
    """Return n distinct grays, cycling if needed."""
    return [GRAYS[i % len(GRAYS)] for i in range(n)]


# 1. PIE CHART — proportional distribution of a category ----------------------
def pie_belt_zone(df: pd.DataFrame):
    if df.empty:
        return _empty()
    counts = df["belt_zone"].value_counts()
    fig, ax = _base(figsize=(5.5, 4.6))
    wedges, texts, autotexts = ax.pie(
        counts.values,
        labels=counts.index.astype(str),
        autopct="%1.1f%%",
        colors=_grays(len(counts)),
        textprops={"color": FG, "fontsize": 10},
        wedgeprops={"edgecolor": BG, "linewidth": 1.5},
    )
    for at in autotexts:
        at.set_color(BG)
        at.set_fontweight("bold")
    _title(ax, "Asteroids by Belt Zone")
    ax.axis("equal")
    return fig


# 2. HISTOGRAM — frequency distribution of a numerical column -----------------
def hist_diameter(df: pd.DataFrame):
    if df.empty:
        return _empty()
    fig, ax = _base()
    sns.histplot(df["diameter"], bins=20, color=ACCENT, edgecolor=BG, ax=ax)
    _title(ax, "Distribution of Asteroid Diameters")
    ax.set_xlabel("Diameter (km)")
    ax.set_ylabel("Count")
    return fig


# 3. LINE CHART — trend over sequence -----------------------------------------
def line_diameter_by_number(df: pd.DataFrame):
    if df.empty:
        return _empty()
    d = df.sort_values("number")
    fig, ax = _base()
    ax.plot(d["number"], d["diameter"], color=GRAYS[2], linewidth=1.1, marker="o",
            markersize=3, label="Diameter")
    roll = d["diameter"].rolling(10, min_periods=1).mean()
    ax.plot(d["number"], roll, color=ACCENT, linewidth=2, label="10-pt rolling mean")
    _title(ax, "Diameter Across Discovery Sequence")
    ax.set_xlabel("Catalog number (discovery order)")
    ax.set_ylabel("Diameter (km)")
    _legend(ax)
    return fig


# 4. BAR CHART — compare values across categories -----------------------------
def bar_mean_diameter_by_zone(df: pd.DataFrame):
    if df.empty:
        return _empty()
    means = df.groupby("belt_zone", observed=True)["diameter"].mean().reindex(
        ["Inner Belt", "Middle Belt", "Outer Belt"]
    ).dropna()
    fig, ax = _base()
    zones = means.index.astype(str)
    sns.barplot(x=zones, y=means.values, hue=zones, legend=False,
                palette=_grays(len(means)), ax=ax, edgecolor=BG)
    _title(ax, "Mean Diameter by Belt Zone")
    ax.set_xlabel("Belt zone")
    ax.set_ylabel("Mean diameter (km)")
    return fig


# 5. SCATTER PLOT — relationship between two numerical variables --------------
def scatter_a_vs_e(df: pd.DataFrame):
    if df.empty:
        return _empty()
    fig, ax = _base()
    sns.scatterplot(
        data=df, x="a", y="e", hue="belt_zone", size="diameter",
        sizes=(20, 300), palette=_grays(3), alpha=0.85, ax=ax, edgecolor=BG,
    )
    _title(ax, "Semi-major Axis vs. Eccentricity")
    ax.set_xlabel("Semi-major axis a (AU)")
    ax.set_ylabel("Eccentricity e")
    _legend(ax, loc="upper right", framealpha=0.9)
    return fig


# 6. BOX PLOT — spread, median, and outliers ----------------------------------
def box_inclination_by_zone(df: pd.DataFrame):
    if df.empty:
        return _empty()
    fig, ax = _base()
    order = ["Inner Belt", "Middle Belt", "Outer Belt"]
    present = [z for z in order if z in df["belt_zone"].astype(str).unique()]
    sns.boxplot(data=df, x="belt_zone", y="i", order=present, hue="belt_zone",
                legend=False, palette=_grays(len(present)), ax=ax)
    _title(ax, "Inclination Spread by Belt Zone")
    ax.set_xlabel("Belt zone")
    ax.set_ylabel("Inclination (deg)")
    return fig


# 7. HEATMAP — correlation matrix of numeric features -------------------------
def heatmap_correlation(df: pd.DataFrame):
    if df.empty:
        return _empty()
    cols = ["a", "e", "i", "om", "w", "ma", "H", "diameter", "period_years",
            "velocity_kms"]
    corr = df[cols].corr()
    fig, ax = _base(figsize=(7.5, 6))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap=MONO_ACCENT, vmin=-1, vmax=1,
                linewidths=0.5, linecolor=BG, ax=ax,
                annot_kws={"size": 7, "color": FG},
                cbar_kws={"shrink": 0.8})
    _title(ax, "Correlation Matrix of Orbital & Physical Features")
    ax.tick_params(colors=FG)
    return fig


# 8. AREA CHART — cumulative trend over sequence ------------------------------
def area_cumulative_count(df: pd.DataFrame):
    if df.empty:
        return _empty()
    d = df.sort_values("number")
    cum = np.arange(1, len(d) + 1)
    fig, ax = _base()
    ax.fill_between(d["number"], cum, color=ACCENT, alpha=0.35)
    ax.plot(d["number"], cum, color=ACCENT, linewidth=1.6)
    _title(ax, "Cumulative Count Across Discovery Sequence")
    ax.set_xlabel("Catalog number (discovery order)")
    ax.set_ylabel("Cumulative asteroids")
    return fig


# 9. COUNT PLOT — frequency count of a categorical variable -------------------
def count_size_class(df: pd.DataFrame):
    if df.empty:
        return _empty()
    fig, ax = _base()
    order = ["Small (<50)", "Medium (50-100)", "Large (100-200)",
             "Very Large (200-500)", "Giant (>500)"]
    present = [c for c in order if c in df["size_class"].astype(str).unique()]
    sns.countplot(data=df, x="size_class", order=present, hue="size_class",
                  legend=False, palette=_grays(len(present)), ax=ax, edgecolor=BG)
    _title(ax, "Asteroid Count by Size Class")
    ax.set_xlabel("Size class (diameter km)")
    ax.set_ylabel("Count")
    ax.tick_params(axis="x", labelrotation=20)
    return fig


# 10. VIOLIN PLOT — distribution & probability density ------------------------
def violin_ecc_by_zone(df: pd.DataFrame):
    if df.empty:
        return _empty()
    fig, ax = _base()
    order = ["Inner Belt", "Middle Belt", "Outer Belt"]
    present = [z for z in order if z in df["belt_zone"].astype(str).unique()]
    sns.violinplot(data=df, x="belt_zone", y="e", order=present, hue="belt_zone",
                   legend=False, palette=_grays(len(present)), ax=ax, inner="box")
    _title(ax, "Eccentricity Density by Belt Zone")
    ax.set_xlabel("Belt zone")
    ax.set_ylabel("Eccentricity e")
    return fig


# --- UNIQUE: Kirkwood gap analysis -------------------------------------------
def kirkwood_gaps(df: pd.DataFrame):
    """
    Semi-major-axis histogram annotated with the major Kirkwood gaps —
    the orbital resonances with Jupiter that sculpt the main belt. This is a
    domain-specific view of the same `a` distribution most charts only imply.
    """
    if df.empty:
        return _empty()
    fig, ax = _base(figsize=(8, 4.4))
    ax.hist(df["a"], bins=40, color=GRAYS[2], edgecolor=BG)
    ymax = ax.get_ylim()[1]
    for a_gap, label in KIRKWOOD_GAPS:
        ax.axvline(a_gap, color=ACCENT, linestyle="--", linewidth=1.4, alpha=0.9)
        ax.text(a_gap, ymax * 0.96, f"{label}", color=ACCENT, fontsize=9,
                ha="center", va="top", fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", fc=BG, ec=ACCENT, lw=0.8))
    _title(ax, "Kirkwood Gaps — Resonance Structure of the Belt")
    ax.set_xlabel("Semi-major axis a (AU)")
    ax.set_ylabel("Count")
    return fig


# --- BONUS: Bubble chart (scatter + size + accent-mapped color) --------------
def bubble_H_vs_diameter(df: pd.DataFrame):
    if df.empty:
        return _empty()
    fig, ax = _base()
    sc = ax.scatter(df["H"], df["diameter"], s=df["a"] * 60, c=df["i"],
                    cmap=MONO_ACCENT, alpha=0.8, edgecolor=BG, linewidth=0.5)
    _title(ax, "Absolute Magnitude vs. Diameter (bubble = a, color = i)")
    ax.set_xlabel("Absolute magnitude H (mag)")
    ax.set_ylabel("Diameter (km)")
    cb = fig.colorbar(sc, ax=ax, shrink=0.85)
    cb.set_label("Inclination (deg)", color=FG)
    cb.ax.yaxis.set_tick_params(color=FG)
    plt.setp(plt.getp(cb.ax.axes, "yticklabels"), color=FG)
    return fig


# --- BONUS: Pair plot --------------------------------------------------------
def pairplot_core(df: pd.DataFrame):
    if df.empty:
        return _empty()
    cols = ["a", "e", "i", "diameter"]
    g = sns.pairplot(df[cols + ["belt_zone"]], hue="belt_zone",
                     palette=_grays(3), corner=True,
                     plot_kws={"alpha": 0.7, "s": 18})
    g.figure.suptitle("Pairwise Relationships of Core Features", y=1.02,
                      fontsize=13, fontweight="bold")
    return g.figure


# Registry used by app.py to render the 10 required charts in order.
CHART_REGISTRY = [
    ("Pie — Belt Zone", pie_belt_zone),
    ("Histogram — Diameter", hist_diameter),
    ("Line — Diameter Sequence", line_diameter_by_number),
    ("Bar — Mean Diameter by Zone", bar_mean_diameter_by_zone),
    ("Scatter — a vs e", scatter_a_vs_e),
    ("Box — Inclination by Zone", box_inclination_by_zone),
    ("Heatmap — Correlation", heatmap_correlation),
    ("Area — Cumulative Count", area_cumulative_count),
    ("Count — Size Class", count_size_class),
    ("Violin — Eccentricity by Zone", violin_ecc_by_zone),
]

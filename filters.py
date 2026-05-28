"""
filters.py
==========
Data loading, cleaning, and filtering functions for the Stardust Atlas dashboard.

Kept free of any Streamlit imports so the logic is unit-testable on its own and
re-usable from the EDA notebook.

Data source: NASA/JPL Small-Body DataBase (SBDB) Query API, sb-class=MBA (main-belt
asteroids), limit=200, full-prec=true.
"""

from __future__ import annotations

import re
import numpy as np
import pandas as pd

# --- Column reference (raw SBDB fields) --------------------------------------
# full_name : "1 Ceres (A801 AA)"            a : semi-major axis (AU)
# e         : eccentricity                    i : inclination (deg)
# om        : longitude of ascending node     w : argument of perihelion (deg)
# ma        : mean anomaly (deg)              epoch : Julian date
# H         : absolute magnitude (mag)        diameter : km
# -----------------------------------------------------------------------------

NAME_RE = re.compile(r"^\s*(\d+)\s+([A-Za-z][^()]*?)\s*\(([^)]+)\)\s*$")

NUMERIC_COLS = ["a", "e", "i", "om", "w", "ma", "epoch", "H", "diameter"]


def _parse_full_name(full_name: str):
    """Split '  1 Ceres (A801 AA)' -> (1, 'Ceres', 'A801 AA')."""
    m = NAME_RE.match(str(full_name))
    if m:
        return int(m.group(1)), m.group(2).strip(), m.group(3).strip()
    return np.nan, str(full_name).strip(), ""


def load_data(path: str = "data/sbdb_query.csv") -> pd.DataFrame:
    """Load the raw SBDB CSV and run all cleaning / feature-engineering steps."""
    df = pd.read_csv(path)

    # 1. Coerce numeric columns (SBDB sometimes ships them as strings).
    for col in NUMERIC_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # 2. Parse the messy full_name field into structured columns.
    parsed = df["full_name"].apply(_parse_full_name)
    df["number"] = [p[0] for p in parsed]
    df["name"] = [p[1] for p in parsed]
    df["designation"] = [p[2] for p in parsed]

    # 3. Drop rows with no usable orbital data, then report/handle missing.
    df = df.dropna(subset=["a", "e", "i"]).copy()

    # 4. Derived / engineered features (categoricals for grouping & charts).
    # 4a. Belt zone by semi-major axis (approx. Kirkwood-gap boundaries).
    df["belt_zone"] = pd.cut(
        df["a"],
        bins=[0, 2.5, 2.82, 100],
        labels=["Inner Belt", "Middle Belt", "Outer Belt"],
    )

    # 4b. Size class by diameter (km).
    df["size_class"] = pd.cut(
        df["diameter"],
        bins=[0, 50, 100, 200, 500, np.inf],
        labels=["Small (<50)", "Medium (50-100)", "Large (100-200)",
                "Very Large (200-500)", "Giant (>500)"],
    )

    # 4c. Brightness class by absolute magnitude H (lower H = brighter/bigger).
    df["brightness_class"] = pd.cut(
        df["H"],
        bins=[-np.inf, 6, 8, 10, np.inf],
        labels=["Very Bright", "Bright", "Moderate", "Faint"],
    )

    # 4d. Orbital period (years) from Kepler's third law: P = a^1.5.
    df["period_years"] = df["a"] ** 1.5

    # 4e. Relative mass proxy: assuming similar density, mass scales with
    # diameter cubed. Expressed relative to the largest body (Ceres = 1.0).
    if df["diameter"].notna().any():
        df["rel_mass"] = (df["diameter"] / df["diameter"].max()) ** 3
    else:
        df["rel_mass"] = np.nan

    # 4f. Mean orbital velocity (km/s): circular-orbit approximation
    # v = v_earth / sqrt(a), with Earth's mean speed = 29.78 km/s at 1 AU.
    df["velocity_kms"] = 29.78 / np.sqrt(df["a"])

    # 5. Stable ordering by catalog number (proxy for discovery sequence).
    df = df.sort_values("number").reset_index(drop=True)

    return df


# -----------------------------------------------------------------------------
# Filter helpers — each takes a DataFrame and returns a filtered DataFrame.
# app.py composes them so every chart sees the same filtered frame.
# -----------------------------------------------------------------------------

def filter_by_search(df: pd.DataFrame, query: str) -> pd.DataFrame:
    """Search / text filter on name or provisional designation."""
    if not query:
        return df
    q = query.strip().lower()
    # regex=False so special characters ( [ * etc. are treated literally and
    # never raise a regex-compile error from the search box.
    mask = (
        df["name"].str.lower().str.contains(q, na=False, regex=False)
        | df["designation"].str.lower().str.contains(q, na=False, regex=False)
    )
    return df[mask]


def filter_by_category(df: pd.DataFrame, column: str, value: str) -> pd.DataFrame:
    """Single-select category dropdown filter ('All' = no filter)."""
    if value in (None, "All"):
        return df
    return df[df[column] == value]


def filter_by_multiselect(df: pd.DataFrame, column: str, values) -> pd.DataFrame:
    """Multi-select filter: keep rows whose column value is in `values`."""
    if not values:
        return df
    return df[df[column].isin(values)]


def filter_by_range(df: pd.DataFrame, column: str, lo: float, hi: float) -> pd.DataFrame:
    """Numerical range-slider filter (inclusive)."""
    return df[(df[column] >= lo) & (df[column] <= hi)]


def filter_by_number_range(df: pd.DataFrame, lo: int, hi: int) -> pd.DataFrame:
    """
    Discovery-sequence filter on catalog number.
    (The dataset has no calendar dates; catalog number is the natural sequence
    proxy, since asteroids are numbered roughly in order of discovery.)
    """
    return df[(df["number"] >= lo) & (df["number"] <= hi)]


def kpis(df: pd.DataFrame) -> dict:
    """Summary KPIs for the cards at the top of the dashboard."""
    blank = {
        "count": 0, "mean_diameter": 0, "mean_a": 0,
        "largest_name": "-", "largest_diameter": 0,
        "smallest_name": "-", "smallest_diameter": 0,
        "max_inc": 0, "fastest_name": "-", "fastest_velocity": 0,
    }
    if df.empty or not df["diameter"].notna().any():
        return blank
    largest = df.loc[df["diameter"].idxmax()]
    smallest = df.loc[df["diameter"].idxmin()]
    fastest = df.loc[df["velocity_kms"].idxmax()]
    return {
        "count": len(df),
        "mean_diameter": df["diameter"].mean(),
        "mean_a": df["a"].mean(),
        "largest_name": largest["name"],
        "largest_diameter": largest["diameter"],
        "smallest_name": smallest["name"],
        "smallest_diameter": smallest["diameter"],
        "max_inc": df["i"].max(),
        "fastest_name": fastest["name"],
        "fastest_velocity": fastest["velocity_kms"],
    }

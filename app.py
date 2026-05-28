"""
app.py — Stardust Atlas
=======================
Interactive data-visualization dashboard for main-belt asteroids
(NASA/JPL Small-Body DataBase).

Author : Haiqa Farid
Course : Exploratory Data Analysis

Run locally:
    streamlit run app.py

Stack: Python | Pandas | NumPy | Matplotlib | Seaborn | Streamlit
"""

from __future__ import annotations

import warnings
warnings.filterwarnings("ignore")

import matplotlib.pyplot as plt
import streamlit as st

import charts
import filters

# --- Author identity (shown in header + footer) ------------------------------
STUDENT_NAME = "Haiqa Farid"
SAP_ID = ""  # <- add your SAP ID here; it will appear in the header automatically

# --- Page config -------------------------------------------------------------
st.set_page_config(
    page_title="Stardust Atlas - Main-Belt Asteroids",
    page_icon="*",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Monochrome theme polish -------------------------------------------------
st.markdown(
    """
    <style>
    .stApp { background-color: #0a0c10; }
    .block-container { padding-top: 2rem; }
    h1, h2, h3 { color: #e8eaed; }
    [data-testid="stMetric"] {
        background: #0f1216; border: 1px solid #2a2e35;
        border-radius: 12px; padding: 14px 16px;
    }
    [data-testid="stMetricLabel"] { color: #868c95; }
    [data-testid="stSidebar"] { background-color: #0f1216; }
    a { color: #e0a82e !important; }
    </style>
    """,
    unsafe_allow_html=True,
)


def show(fig):
    """Render a Matplotlib figure in Streamlit and close it to avoid leaking
    figures across reruns (every filter change reruns the whole script)."""
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


@st.cache_data
def get_data():
    return filters.load_data("data/sbdb_query.csv")


df_raw = get_data()

# --- Header ------------------------------------------------------------------
st.title("Stardust Atlas")
_credit = f"By {STUDENT_NAME}" + (f"  ·  SAP ID {SAP_ID}" if SAP_ID else "")
st.caption(
    "An interactive atlas of main-belt asteroids - orbital and physical "
    "parameters from NASA/JPL's Small-Body DataBase (sb-class=MBA, 200 bodies).  "
    f"{_credit}"
)

# =============================================================================
# SIDEBAR — all six required filter types
# =============================================================================
st.sidebar.header("Filters")
st.sidebar.caption(f"Dashboard by {STUDENT_NAME}")

if "reset" not in st.session_state:
    st.session_state.reset = 0
if st.sidebar.button("Reset / Clear filters", use_container_width=True):
    st.session_state.reset += 1
    st.rerun()
key = st.session_state.reset

# 1. Search / text filter
search = st.sidebar.text_input(
    "Search by name or designation", value="", key=f"search_{key}",
    placeholder="Ceres, Vesta, A852...",
)

# 2. Category filter (single-select dropdown)
zone_options = ["All"] + sorted(df_raw["belt_zone"].dropna().astype(str).unique())
zone = st.sidebar.selectbox("Belt zone (category)", zone_options, key=f"zone_{key}")

# 3. Multi-select filter
size_options = sorted(df_raw["size_class"].dropna().astype(str).unique())
sizes = st.sidebar.multiselect(
    "Size class (multi-select)", size_options, default=[], key=f"sizes_{key}"
)

# 4. Numerical range slider — diameter
d_min, d_max = float(df_raw["diameter"].min()), float(df_raw["diameter"].max())
d_lo, d_hi = st.sidebar.slider(
    "Diameter range (km)", d_min, d_max, (d_min, d_max), key=f"diam_{key}"
)

# 5. Numerical range slider — semi-major axis
a_min, a_max = float(df_raw["a"].min()), float(df_raw["a"].max())
a_lo, a_hi = st.sidebar.slider(
    "Semi-major axis a (AU)", a_min, a_max, (a_min, a_max), step=0.01, key=f"axis_{key}"
)

# 6. "Date" / sequence range — catalog number (discovery-order proxy)
n_min, n_max = int(df_raw["number"].min()), int(df_raw["number"].max())
n_lo, n_hi = st.sidebar.slider(
    "Discovery sequence (catalog #)", n_min, n_max, (n_min, n_max), key=f"num_{key}"
)
st.sidebar.caption(
    "No calendar dates exist in this dataset, so catalog number is used as the "
    "discovery-sequence filter."
)

# --- Apply every filter to ONE frame so all charts stay in sync --------------
df = df_raw
df = filters.filter_by_search(df, search)
df = filters.filter_by_category(df, "belt_zone", zone)
df = filters.filter_by_multiselect(df, "size_class", sizes)
df = filters.filter_by_range(df, "diameter", d_lo, d_hi)
df = filters.filter_by_range(df, "a", a_lo, a_hi)
df = filters.filter_by_number_range(df, n_lo, n_hi)

# =============================================================================
# KPI SUMMARY CARDS
# =============================================================================
k = filters.kpis(df)
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Asteroids shown", f"{k['count']}", f"of {len(df_raw)} total")
c2.metric("Mean diameter", f"{k['mean_diameter']:.1f} km")
c3.metric("Largest", f"{k['largest_diameter']:.0f} km", k["largest_name"])
c4.metric("Mean a", f"{k['mean_a']:.2f} AU")
c5.metric("Fastest", f"{k['fastest_velocity']:.1f} km/s", k["fastest_name"])

if df.empty:
    st.warning("No asteroids match the current filters. Try widening a range or "
               "clearing filters.")
    st.stop()

# =============================================================================
# NAMED-ASTEROID SPOTLIGHT (unique feature)
# =============================================================================
st.subheader("Asteroid spotlight")
spot_names = df.sort_values("number")["name"].tolist()
pick = st.selectbox("Pick an asteroid to profile", spot_names, key=f"spot_{key}")
row = df[df["name"] == pick].iloc[0]
s1, s2, s3, s4, s5 = st.columns(5)
s1.metric("Diameter", f"{row['diameter']:.1f} km")
s2.metric("Orbital velocity", f"{row['velocity_kms']:.2f} km/s")
s3.metric("Orbital period", f"{row['period_years']:.2f} yr")
s4.metric("Relative mass", f"{row['rel_mass']:.4f}", "vs. Ceres = 1.0")
s5.metric("Belt zone", str(row["belt_zone"]), str(row["size_class"]))
st.caption(
    f"#{int(row['number'])} {row['name']} ({row['designation']}) - "
    f"a = {row['a']:.3f} AU, e = {row['e']:.3f}, i = {row['i']:.2f} deg, "
    f"H = {row['H']:.2f} mag"
)

st.divider()

# =============================================================================
# CHARTS — grouped logically, all driven by the filtered frame `df`
# =============================================================================
st.subheader("Belt structure")
b1, b2 = st.columns(2)
with b1:
    show(charts.kirkwood_gaps(df))      # unique: Kirkwood gap analysis
with b2:
    show(charts.scatter_a_vs_e(df))

st.subheader("Distributions")
r1c1, r1c2 = st.columns(2)
with r1c1:
    show(charts.hist_diameter(df))
with r1c2:
    show(charts.count_size_class(df))

st.subheader("Composition & Comparison")
r2c1, r2c2 = st.columns(2)
with r2c1:
    show(charts.pie_belt_zone(df))
with r2c2:
    show(charts.bar_mean_diameter_by_zone(df))

st.subheader("Relationships & Density")
r3c1, r3c2 = st.columns(2)
with r3c1:
    show(charts.bubble_H_vs_diameter(df))
with r3c2:
    show(charts.violin_ecc_by_zone(df))

st.subheader("Spread, Sequence & Correlation")
r4c1, r4c2 = st.columns(2)
with r4c1:
    show(charts.box_inclination_by_zone(df))
with r4c2:
    show(charts.line_diameter_by_number(df))
show(charts.area_cumulative_count(df))
show(charts.heatmap_correlation(df))

# --- Optional: pair plot (bonus) and raw data --------------------------------
with st.expander("Bonus - pairwise relationships (pair plot)"):
    show(charts.pairplot_core(df))

with st.expander("View filtered data table"):
    st.dataframe(
        df[["number", "name", "designation", "a", "e", "i", "H", "diameter",
            "velocity_kms", "rel_mass", "belt_zone", "size_class"]].reset_index(drop=True),
        use_container_width=True, height=320,
    )

st.caption(
    f"Source: NASA/JPL SBDB Query API | Built with Pandas, Matplotlib, Seaborn & "
    f"Streamlit | Stardust Atlas by {STUDENT_NAME}"
)

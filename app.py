"""
app.py — Stardust Atlas
=======================
Interactive data-visualization dashboard for main-belt asteroids
(NASA/JPL Small-Body DataBase).

Run locally:
    streamlit run app.py

Stack: Python · Pandas · NumPy · Matplotlib · Seaborn · Streamlit
"""

from __future__ import annotations

import warnings
warnings.filterwarnings("ignore")

import streamlit as st

import charts
import filters

# --- Page config -------------------------------------------------------------
st.set_page_config(
    page_title="Stardust Atlas — Main-Belt Asteroids",
    page_icon="*",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Light CSS polish (consistent dark theme) --------------------------------
st.markdown(
    """
    <style>
    .stApp { background-color: #05070f; }
    .block-container { padding-top: 2rem; }
    h1, h2, h3 { color: #e6ebf5; }
    [data-testid="stMetric"] {
        background: #0d1117; border: 1px solid #2a2f3a;
        border-radius: 12px; padding: 14px 16px;
    }
    [data-testid="stMetricLabel"] { color: #8b93a7; }
    [data-testid="stSidebar"] { background-color: #0a0e1a; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def get_data():
    """Load + clean once, cached across reruns."""
    return filters.load_data("data/sbdb_query.csv")


df_raw = get_data()

# --- Header ------------------------------------------------------------------
st.title("Stardust Atlas")
st.caption(
    "An interactive atlas of main-belt asteroids — orbital and physical "
    "parameters from NASA/JPL's Small-Body DataBase (sb-class=MBA, 200 bodies)."
)

# =============================================================================
# SIDEBAR — all six required filter types
# =============================================================================
st.sidebar.header("Filters")

# Reset / Clear filters button (uses a session-state nonce to reset widgets).
if "reset" not in st.session_state:
    st.session_state.reset = 0
if st.sidebar.button("Reset / Clear filters", use_container_width=True):
    st.session_state.reset += 1
    st.rerun()
key = st.session_state.reset  # changes widget keys to force defaults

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
c1, c2, c3, c4 = st.columns(4)
c1.metric("Asteroids shown", f"{k['count']}", f"of {len(df_raw)} total")
c2.metric("Mean diameter", f"{k['mean_diameter']:.1f} km")
c3.metric("Largest", f"{k['largest_diameter']:.0f} km", k["largest_name"])
c4.metric("Mean a", f"{k['mean_a']:.2f} AU")

if df.empty:
    st.warning("No asteroids match the current filters. Try widening a range or "
               "clearing filters.")
    st.stop()

st.divider()

# =============================================================================
# CHARTS — grouped logically, all driven by the filtered frame `df`
# =============================================================================
st.subheader("Distributions")
r1c1, r1c2 = st.columns(2)
with r1c1:
    st.pyplot(charts.hist_diameter(df), use_container_width=True)
with r1c2:
    st.pyplot(charts.count_size_class(df), use_container_width=True)

st.subheader("Composition & Comparison")
r2c1, r2c2 = st.columns(2)
with r2c1:
    st.pyplot(charts.pie_belt_zone(df), use_container_width=True)
with r2c2:
    st.pyplot(charts.bar_mean_diameter_by_zone(df), use_container_width=True)

st.subheader("Relationships")
r3c1, r3c2 = st.columns(2)
with r3c1:
    st.pyplot(charts.scatter_a_vs_e(df), use_container_width=True)
with r3c2:
    st.pyplot(charts.bubble_H_vs_diameter(df), use_container_width=True)

st.subheader("Spread & Density")
r4c1, r4c2 = st.columns(2)
with r4c1:
    st.pyplot(charts.box_inclination_by_zone(df), use_container_width=True)
with r4c2:
    st.pyplot(charts.violin_ecc_by_zone(df), use_container_width=True)

st.subheader("Sequence & Correlation")
r5c1, r5c2 = st.columns(2)
with r5c1:
    st.pyplot(charts.line_diameter_by_number(df), use_container_width=True)
with r5c2:
    st.pyplot(charts.area_cumulative_count(df), use_container_width=True)

st.pyplot(charts.heatmap_correlation(df), use_container_width=True)

# --- Optional: pair plot (bonus) and raw data --------------------------------
with st.expander("Bonus — pairwise relationships (pair plot)"):
    st.pyplot(charts.pairplot_core(df), use_container_width=True)

with st.expander("View filtered data table"):
    st.dataframe(
        df[["number", "name", "designation", "a", "e", "i", "H", "diameter",
            "belt_zone", "size_class"]].reset_index(drop=True),
        use_container_width=True, height=320,
    )

st.caption(
    "Source: NASA/JPL SBDB Query API · Built with Pandas, Matplotlib, Seaborn & "
    "Streamlit · Stardust Atlas"
)

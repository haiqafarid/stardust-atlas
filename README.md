# Stardust Atlas — Data Visualization Dashboard

An interactive data-visualization dashboard analyzing **main-belt asteroids** from NASA/JPL's Small-Body DataBase (SBDB). Built with Python, Pandas, NumPy, Matplotlib, Seaborn, and Streamlit.

> **Course:** Exploratory Data Analysis · **Project:** Data Visualization Dashboard
> **Dataset:** JPL Solar System Bodies (SBDB Query API, `sb-class=MBA`, 200 bodies)

---

## Dataset

`data/sbdb_query.csv` is a direct export from the NASA/JPL SBDB Query API:

```
https://ssd-api.jpl.nasa.gov/sbdb_query.api?fields=full_name,a,e,i,om,w,ma,epoch,H,diameter&full-prec=true&limit=200&sb-class=MBA
```

| Column | Meaning | Unit |
| --- | --- | --- |
| `full_name` | Number + name + provisional designation | — |
| `a` | Semi-major axis | AU |
| `e` | Eccentricity | — |
| `i` | Inclination to the ecliptic | deg |
| `om` | Longitude of ascending node (Ω) | deg |
| `w` | Argument of perihelion (ω) | deg |
| `ma` | Mean anomaly | deg |
| `epoch` | Orbital epoch | Julian date |
| `H` | Absolute magnitude | mag |
| `diameter` | Estimated diameter | km |

The file name is kept exactly as provided and is **not** renamed.

## Project structure

```
stardust-atlas/
├── data/
│   └── sbdb_query.csv        # provided dataset (not renamed)
├── notebooks/
│   └── analysis.ipynb        # exploratory data analysis
├── app.py                    # main Streamlit dashboard
├── charts.py                 # all visualization functions (Matplotlib/Seaborn)
├── filters.py                # data loading, cleaning, and filter functions
├── requirements.txt          # dependencies
└── README.md
```

## How to run

```bash
# 1. (optional) create a virtual environment
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2. install dependencies
pip install -r requirements.txt

# 3. launch the dashboard
streamlit run app.py
```

The dashboard opens at <http://localhost:8501>.

To explore the analysis notebook:

```bash
jupyter notebook notebooks/analysis.ipynb
```

## Features

### Data cleaning (Pandas)
- Coerces string numeric fields to numbers.
- Parses the packed `full_name` into `number`, `name`, and `designation`.
- Handles missing values and engineers categorical features: `belt_zone`, `size_class`, `brightness_class`, plus `period_years` (Kepler's third law).

### Charts (Matplotlib / Seaborn) — 10 required + 2 bonus
1. **Pie** — asteroids by belt zone (part-to-whole)
2. **Histogram** — diameter distribution
3. **Line** — diameter across discovery sequence (with rolling mean)
4. **Bar** — mean diameter by belt zone
5. **Scatter** — semi-major axis vs. eccentricity (size = diameter, color = zone)
6. **Box** — inclination spread by belt zone
7. **Heatmap** — correlation matrix of all numeric features
8. **Area** — cumulative count across discovery sequence
9. **Count** — asteroids per size class
10. **Violin** — eccentricity density by belt zone
- **Bonus:** bubble chart (H vs. diameter) and pair plot

Every chart has a title, labeled axes, a legend where applicable, and a consistent dark "space" theme.

### Filters (all six types, all linked to every chart)
- **Search / text** — by name or designation
- **Category dropdown** — belt zone
- **Multi-select** — size class
- **Numeric range sliders** — diameter and semi-major axis
- **Discovery-sequence range** — catalog number (this dataset has no calendar dates, so catalog number is the natural sequence proxy)
- **Reset / clear** — restores all filters to default

Applying any filter updates **all** charts and the KPI cards simultaneously, because every chart reads from the same filtered DataFrame.

## Key insights

- The semi-major-axis vs. eccentricity view reveals the belt's sub-structure: the Kirkwood resonance gaps cleanly separate inner, middle, and outer zones.
- `H` (absolute magnitude) and `diameter` are strongly correlated — magnitude is effectively a size proxy.
- The size distribution is heavily right-skewed: Ceres (~939 km) dominates while most bodies are 50–200 km.
- Most asteroids have modest eccentricity and inclination, with a long tail of dynamically "excited" bodies (inclination up to ~35°).

## Deployment (optional)

The dashboard deploys free on **Streamlit Community Cloud**: push this folder to GitHub, then point <https://share.streamlit.io> at `app.py`. It also runs on Render or Railway as a Python web service (start command: `streamlit run app.py --server.port $PORT`).

## Tech stack

Python 3 · Pandas · NumPy · Matplotlib · Seaborn · Streamlit

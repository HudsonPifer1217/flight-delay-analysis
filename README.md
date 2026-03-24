# U.S. Flight Delay Analysis (2020–2025)

**What actually causes flight delays?** This project analyzes 36.3 million domestic U.S. flights over five years to separate the noise from the signal — moving past the common assumption that weather is the primary culprit.

---

## Key Findings

- **Operational congestion beats weather as a daily driver.** Weather affects only ~1% of flights, but taxi-out time (airport congestion) and departure hour are consistently among the strongest predictors of delay probability.

- **The later you fly, the more likely you are delayed.** Early morning flights (5–7 AM) have a ~9–12% delay rate. By evening (6–9 PM), that climbs to ~30–31% — nearly triple — driven by schedule buffer erosion that compounds throughout the day.

- **This effect is worse in summer.** A formal interaction test confirms departure hour's impact on delay probability nearly doubles in July compared to baseline months, as peak-season capacity leaves no room for recovery.

- **When weather does strike, it hits small airports hardest.** The worst weather delay hotspots are not major hubs like LAX or JFK — they are small regional airports in mountainous and snow-prone regions (Sun Valley, ID; Great Falls, MT; Aspen, CO). Local geography mediates how disruptive weather becomes.

- **Airline choice matters, even after controlling for everything else.** Logistic regression confirms that airline identity remains a statistically significant predictor of delay probability after controlling for time of day, congestion, season, and origin airport — evidence of real operational differences between carriers.

---

## Visualizations

### Delay Rate by Hour of Day
The cascading delay effect is one of the clearest signals in the data.

![Delay Rate by Departure Hour](visuals/DelayRateByHour.png)

### Monthly Delay Rate (2020–2025)
The COVID-19 drop in 2020 validates the data: lower congestion → fewer delays. Seasonal cycles are visible every year.

![Monthly Delay Rate](visuals/MonthlyDelayRate.png)

### Logistic Regression: Top 20 Delay Drivers
The most extreme coefficients are not weather or time-of-day — they are specific small regional airports with binary operational profiles.

![Top 20 Feature Coefficients](visuals/Feature_Importance.png)

### ROC Curve
A balanced logistic regression using only operational metadata achieves AUC = 0.688.

![ROC Curve](visuals/ROCCurve.png)

### Interactive Maps
- [Weather Delay Hotspot Map](visuals/WeatherDelayMap.html) — bubble = frequency, color = conditional severity
- [Animated Monthly Map](visuals/WeatherDelayAnimationMap.html) — watch hotspots shift from Mountain West (winter) to East Coast (summer)

---

## Methods

### Data
- **Source:** [BTS Airline On-Time Performance Data](https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr)
- **Coverage:** January 2020 – November 2025
- **Raw size:** 71 monthly CSV files (~17 GB) → cleaned to ~900 MB Parquet
- **Final dataset:** 36,367,047 flights after removing cancelled, diverted, and non-contiguous U.S. flights

### Pipeline
71 monthly CSVs were stream-merged using DuckDB (avoiding full in-memory load), then filtered to a clean Parquet file. Latitude/longitude data for airport mapping was joined from the OpenFlights `airports-extended` dataset.

### Modeling
A **balanced logistic regression** (sklearn, `class_weight='balanced'`) was fit on a 200K-flight stratified sample to address the ~78/22 class imbalance. Features include: taxi-out time, departure hour, flight distance, month, airline, and origin airport (one-hot encoded).

Formal interaction hypotheses were evaluated using statsmodels logistic regression with `C(Month) * DepHour` and `WeatherPresent * LargeHub` interaction terms.

### Evaluation
- **ROC-AUC:** 0.688 (meaningfully above random = 0.5)
- **Recall on delayed flights:** 61.4% (balanced model catches most actual delays)
- **Interpretation:** The model is designed as an explanatory tool for identifying high-risk operational profiles, not a per-flight prediction engine.

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.13 | Core language |
| DuckDB | Large-scale SQL queries on Parquet (36M+ rows) |
| pandas / NumPy | Data manipulation |
| scikit-learn | Logistic regression, preprocessing, model evaluation |
| statsmodels | Interaction term modeling and p-values |
| SciPy | Chi-square and Kruskal-Wallis hypothesis tests |
| Matplotlib | Static visualizations |
| Plotly | Interactive geographic maps |
| Jupyter | Analysis notebooks |

---

## Project Structure

```
flight-delay-analysis/
├── README.md
├── requirements.txt
│
├── notebooks/
│   ├── 01_data_pipeline.ipynb     # DuckDB pipeline: CSV → cleaned Parquet
│   ├── 02_eda.ipynb               # Distributions, seasonality, airline/airport variation
│   ├── 03_weather_analysis.ipynb  # Weather deep-dive: geography, severity, seasonality
│   └── 04_modeling.ipynb          # Logistic regression, feature importance, interactions
│
├── scripts/
│   ├── combine_data.py            # Merges 71 monthly CSVs via DuckDB
│   └── create_parquet.py          # Converts combined CSV to Parquet
│
├── visuals/
│   ├── *.png                      # Static charts referenced in notebooks and report
│   └── *.html                     # Interactive Plotly maps
│
├── data/
│   ├── airports.csv               # Airport IATA codes with lat/lon (OpenFlights)
│   └── airports-extended.dat      # Full OpenFlights airport reference data
│   # *.parquet files are gitignored (too large for version control)
│
└── docs/
    └── FinalReport.md             # Full analysis write-up with findings and conclusions
```

---

## How to Run

### 1. Set up the environment

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Acquire raw data

Download monthly CSVs from the [BTS On-Time Performance portal](https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr) (January 2020 – November 2025) into the `data/` directory.

### 3. Build the data pipeline

```bash
python scripts/combine_data.py    # Merges CSVs → data/master_flights.parquet
python scripts/create_parquet.py  # Optional: re-creates parquet from combined CSV
```

### 4. Run the notebooks in order

```bash
jupyter notebook
```

Open and run: `01_data_pipeline` → `02_eda` → `03_weather_analysis` → `04_modeling`

---

## Hypothesis Results

| # | Hypothesis | Result |
|---|-----------|--------|
| H1 | Weather disproportionately drives *severe* delays | **Supported** |
| H2 | Taxi-out time stronger predictor than seasonality | **Supported** |
| H3 | Departure hour effect amplified in summer | **Supported** |
| H4 | Airline identity significant after controlling for other factors | **Supported** |
| H5 | Weather severity greater at small vs. large airports | **Partially supported** (descriptive, not in probability model) |

---

## Data Source

Bureau of Transportation Statistics — Airline On-Time Performance Data
https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr

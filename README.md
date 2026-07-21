# DataInsight

DataInsight is an accessible exploratory data-analysis workspace for researchers and teams who need useful answers from CSV or Excel files without a statistics background.

## What it does

- Profiles data health, missing values, duplicates, outliers and column types.
- Applies conservative, reproducible cleaning defaults without changing the uploaded original.
- Suggests scaling, encoding and redundant-feature checks.
- Generates descriptive statistics, correlations, group comparisons and categorical associations.
- Ranks the most relevant findings in plain language.
- Supports Pearson, Spearman, Kendall and automatic correlation selection.
- Provides a heatmap by default plus optional custom charts.
- Exports the cleaned dataset.

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501` and upload a CSV or Excel workbook. A small sample is available at `sample_data/demo_health.csv`.

## Project structure

- `app.py`: Streamlit interface and pipeline orchestration.
- `modules/`: file loading, profiling, cleaning, feature engineering, statistics and insights.
- `utils/`: translations, plotting and pure statistical helpers.
- `tests/`: core pipeline checks.

## Built with Codex and GPT-5.6

Codex with GPT-5.6 was used to structure the modular application, implement the data pipeline, build the bilingual interface, add statistical safeguards, create the insight-ranking system, debug runtime issues, and iterate on the chart-selection UX. The calculations remain deterministic and auditable; the app uses rule-based insights rather than opaque generated conclusions.

## License

Add the license you prefer before publishing if your hackathon or collaborators require one.

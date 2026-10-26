# Simplified DR Estimator Sample Selector

A Streamlit app for filtering sample profiles using optional **Any / S / M / R** per-drug criteria.

- **Any** (default): no restriction for that drug.
- **S**: susceptible, low, or very low probability of resistance.
- **M**: moderate probability of resistance.
- **R**: resistant, high, or very high probability of resistance.
- All selected drug constraints are combined with **AND**.
- A sample with no conclusion for a selected drug is not treated as susceptible.

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

The two Parquet datasets under `data/` are sourced from the original `vrennie/dr_estimator_sample_selector` project. The original repository remains untouched.

This is a research sample-finding interface, not a clinical treatment recommendation tool.

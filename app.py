"""Simplified DR Estimator sample selection using drug-level profile conclusions."""
import pandas as pd
import streamlit as st

DATA_PATH = "data/summary.parquet"

DRUG_GROUPS = {
    "First-line Drugs": ["rifampicin", "isoniazid", "pyrazinamide", "ethambutol"],
    "BPaLM Drugs": ["bedaquiline", "pretomanid", "linezolid", "levofloxacin", "moxifloxacin"],
    "Other": [
        "clofazimine", "cycloserine", "terizidone", "ethionamide",
        "prothionamide", "delamanid", "amikacin", "capreomycin",
        "kanamycin", "streptomycin", "para_aminosalicylic_acid",
        "imipenem", "meropenem", "rifabutin",
    ],
}

def classification(value):
    """Collapse original drug conclusions into S, M, R; unknown stays unclassified."""
    if pd.isna(value):
        return None
    normalized = " ".join(str(value).strip().lower().replace("_", " ").split())
    if normalized in {"s", "susceptible", "low probability", "very low probability",
                      "low probability of resistance", "very low probability of resistance"}:
        return "S"
    if normalized in {"m", "moderate", "moderate probability",
                      "moderate probability of resistance"}:
        return "M"
    if normalized in {"r", "resistant", "high probability", "very high probability",
                      "high probability of resistance", "very high probability of resistance"}:
        return "R"
    return None


def match_samples(df, selections):
    """Apply AND across selected drug filters; 'Any' is a true wildcard."""
    mask = pd.Series(True, index=df.index)
    for drug, status in selections.items():
        if status not in {"S", "M", "R"}:
            continue
        column = f"{drug}_DrugConclusion"
        if column not in df.columns:
            # No data for a required drug means no sample can satisfy this constraint.
            return df.iloc[0:0].copy()
        mask &= df[column].map(classification).eq(status)
    return df.loc[mask].copy()


@st.cache_data
def load_data():
    return pd.read_parquet(DATA_PATH)


def main():
    st.set_page_config(page_title="Simplified DR Estimator Sample Selector",
                       layout="wide", initial_sidebar_state="expanded")
    st.title("DR Estimator · Sample Selector")
    st.caption("Find samples with specified drug-resistance profiles. Unselected drugs can be S, M or R.")

    try:
        df = load_data()
    except (FileNotFoundError, OSError) as exc:
        st.error(f"Could not load {DATA_PATH}: {exc}")
        st.stop()

    drug_columns = {c.removesuffix("_DrugConclusion") for c in df.columns
                    if c.endswith("_DrugConclusion")}
    selected = {}
    with st.sidebar:
        st.header("Drug resistance profile")
        st.caption("Any = no constraint. Select S, M or R only for drugs that matter.")
        if st.button("Clear all filters", use_container_width=True):
            for group in DRUG_GROUPS.values():
                for drug in group:
                    st.session_state[f"status_{drug}"] = "Any"
            st.rerun()
        for section, drugs in DRUG_GROUPS.items():
            st.subheader(section)
            for drug in drugs:
                selected[drug] = st.selectbox(
                    ("p-Aminosalicylic acid" if drug == "para_aminosalicylic_acid" else drug.capitalize()), ["Any", "S", "M", "R"],
                    index=0, key=f"status_{drug}",
                    help="S: susceptible / low / very low; M: moderate; R: resistant / high / very high",
                    disabled=drug not in drug_columns,
                )
                if drug not in drug_columns:
                    st.caption("Not present in current dataset")

    matches = match_samples(df, selected)
    active = {drug: value for drug, value in selected.items() if value != "Any"}
    col1, col2 = st.columns(2)
    col1.metric("Matching samples", len(matches))
    col2.metric("Active drug filters", len(active))
    if active:
        st.write("**Required profile:** " + " · ".join(f"{drug}: {state}" for drug, state in active.items()))
    else:
        st.info("All samples are eligible. Select S, M or R for one or more drugs to narrow results.")

    sample_list = sorted(matches["Sample"].dropna().astype(str).unique())
    st.subheader("Matching samples")
    st.dataframe(pd.DataFrame({"Sample": sample_list}), hide_index=True, use_container_width=True)
    st.download_button(
        "Download matching samples (CSV)",
        data=pd.DataFrame({"Sample": sample_list}).to_csv(index=False),
        file_name="matching_samples.csv",
        mime="text/csv",
    )
    if sample_list:
        visible = ["Sample"] + [f"{drug}_DrugConclusion" for drug in active
                                if f"{drug}_DrugConclusion" in matches.columns]
        if len(visible) > 1:
            with st.expander("Inspect original drug conclusions"):
                st.dataframe(matches[visible], hide_index=True, use_container_width=True)
    st.caption("Research use only. These classifications are predicted resistance profiles, not clinical susceptibility test results.")


if __name__ == "__main__":
    main()

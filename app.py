"""
Hypertension Patterns Explorer (CMP7005 PRAC1, Task 3)

An educational, decision-support app that helps clinical staff (GPs and practice
nurses) explore hypertension patterns in their patient population.
It is NOT a diagnostic tool and does not make predictions about individual patients.

Run from the repository folder with:  streamlit run app.py
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# -----------------------------------
# PAGE SETTINGS
# -----------------------------------

st.set_page_config(
    page_title="Hypertension Patterns Explorer",
    page_icon="🩺",
    layout="wide",
)

# -----------------------------------
# SETTINGS AND CONSTANTS
# -----------------------------------

DATA_PATH = Path(__file__).parent / "data" / "processed" / "hypertension_cleaned.csv"

# Same colours as the analysis notebook
MAIN_COLOUR = "#257de0"     # blue
SECOND_COLOUR = "#f47230"   # orange
MUTED_COLOUR = "#666666"    # grey

# Saving to CSV loses the category order, so it is set again here
CATEGORY_ORDERS = {
    "Age_Group": ["18-39", "40-59", "60-74", "75+"],
    "BMI_Category": ["Underweight", "Healthy", "Overweight", "Obese"],
    "Waist_Risk": ["Low", "High", "Very high"],
    "BMI_Waist_Agreement": ["Neither high", "High BMI only", "High waist only", "Both high"],
    "Salt_Intake": ["Low", "Normal", "High", "Very High"],
    "Physical_Activity": ["Sedentary", "Light", "Moderate", "Active"],
    "Alcohol_Consumption": ["Non-drinker", "Occasional", "Moderate", "Heavy"],
    "Smoking_Status": ["Never", "Former", "Current"],
    "Stress_Level": ["Low", "Moderate", "High", "Very High"],
    "Sleep_Category": ["Short (<7h)", "Recommended (7-9h)", "Long (>9h)"],
    "Glucose_Category": ["Normal", "Prediabetes", "Diabetes range"],
    "Cholesterol_Category": ["Desirable", "Borderline", "High"],
    "Lifestyle_Risk_Group": ["0", "1", "2", "3", "4+"],
    "NICE_BP_Stage": ["Below 140/90", "Stage 1", "Stage 2", "Severe"],
    "Family_History_HTN": ["No", "Yes"],
    "Gender": ["Female", "Male"],
}


# -----------------------------------
# DATA LOADING
# -----------------------------------

@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    """Load the cleaned dataset and restore the natural order of each category."""
    df = pd.read_csv(path, dtype={"Lifestyle_Risk_Group": str})
    for column, order in CATEGORY_ORDERS.items():
        df[column] = pd.Categorical(df[column], categories=order, ordered=True)
    return df


def show_disclaimer() -> None:
    """Show the non-diagnostic warning at the top of every page."""
    st.warning(
        "**Educational tool – not for diagnosis.** This app shows patterns across a group of "
        "patients. It must not be used to diagnose, predict or make treatment decisions "
        "for individual patients.",
        icon="⚠️",
    )


# Risk factors staff can explore (blood pressure columns are deliberately excluded:
# they define hypertension, so showing them as "risk factors" would be misleading)
RISK_FACTORS = {
    "Age group": "Age_Group",
    "Gender": "Gender",
    "BMI category": "BMI_Category",
    "Waist risk (sex-specific)": "Waist_Risk",
    "BMI vs waist (agreement)": "BMI_Waist_Agreement",
    "Salt intake": "Salt_Intake",
    "Physical activity": "Physical_Activity",
    "Alcohol consumption": "Alcohol_Consumption",
    "Smoking status": "Smoking_Status",
    "Stress level": "Stress_Level",
    "Sleep": "Sleep_Category",
    "Family history of hypertension": "Family_History_HTN",
    "Fasting glucose": "Glucose_Category",
    "Cholesterol": "Cholesterol_Category",
    "Number of risky lifestyle habits": "Lifestyle_Risk_Group",
}

# Short clinical notes from the analysis, shown under each chart
FACTOR_NOTES = {
    "Age_Group": "Age is the strongest single factor. Systolic pressure keeps rising with age, "
                 "while diastolic levels off after about 60.",
    "Gender": "Men have higher rates than women at every age; the gap is not explained by age.",
    "BMI_Category": "Rates rise steadily with BMI. Only 40 patients are underweight, so that group is unreliable.",
    "Waist_Risk": "Uses separate cut-offs for women (80/88 cm) and men (94/102 cm). "
                  "Part of the waist effect is explained by age.",
    "BMI_Waist_Agreement": "Within each gender, patients with a large waist but no obese BMI have higher rates "
                           "than those with an obese BMI but a smaller waist.",
    "Salt_Intake": "One of the strongest modifiable factors, and the pattern is unchanged after "
                   "allowing for age.",
    "Physical_Activity": "A strong modifiable factor: sedentary patients have around 2.5 times "
                         "the rate of active patients.",
    "Alcohol_Consumption": "Rates rise with drinking level for both women and men. 'Non-drinker' "
                           "includes patients whose alcohol answer was blank (an assumption).",
    "Smoking_Status": "Former smokers look highest only because they are older; after allowing "
                      "for age the order is never < former < current.",
    "Stress_Level": "A modest pattern that becomes clearer after allowing for age.",
    "Sleep_Category": "Much of this pattern is explained by age. Only 73 patients sleep over 9 hours.",
    "Family_History_HTN": "A consistent difference that is not explained by age.",
    "Glucose_Category": "Raised glucose and hypertension often occur together. Only 80 patients "
                        "are in the diabetes range. Units: mg/dL.",
    "Cholesterol_Category": "Much of this pattern is explained by age. Units: mg/dL.",
    "Lifestyle_Risk_Group": "Counts five habits: high salt, sedentary, heavy drinking, current smoking "
                            "and high stress. Risks add up at every age.",
}

OUTCOMES = {
    "Dataset label (130/80)": "Hypertension_flag",
    "UK NICE (140/90)": "Hypertension_NICE_flag",
}

SPLIT_OPTIONS = {"No split": None, "Gender": "Gender", "Age group": "Age_Group"}
SPLIT_COLOURS = {
    "Gender": [MAIN_COLOUR, SECOND_COLOUR],
    "Age_Group": ["#a9c9f2", "#6ba5ea", MAIN_COLOUR, "#0d3b73"],
}
SMALL_GROUP = 30   # groups with fewer patients are flagged as unreliable


def rate_table(data: pd.DataFrame, group_col: str, outcome_col: str, split_col: str = None) -> pd.DataFrame:
    """Patients, hypertension cases and rate (%) for each group (and each split group, if chosen)."""
    keys = [group_col] if split_col is None else [group_col, split_col]
    table = (data.groupby(keys, observed=True)[outcome_col]
                 .agg(patients="size", cases="sum").reset_index())
    table["rate"] = (table["cases"] / table["patients"] * 100).round(1)
    table["label"] = table.apply(
        lambda row: f"{row['rate']:.0f}%" + ("*" if row["patients"] < SMALL_GROUP else ""), axis=1)
    return table


def rate_chart(table: pd.DataFrame, group_col: str, group_label: str, split_col: str,
               overall_rate: float, outcome_name: str):
    """Bar chart of hypertension rates, with patient counts on hover and a dashed overall-rate line."""
    colour_settings = {}
    if split_col is not None:
        colour_settings = dict(color=split_col, barmode="group",
                               color_discrete_sequence=SPLIT_COLOURS[split_col],
                               category_orders={split_col: CATEGORY_ORDERS[split_col]})
    else:
        colour_settings = dict(color_discrete_sequence=[MAIN_COLOUR],
                               category_orders={group_col: CATEGORY_ORDERS[group_col]})
    if split_col is not None:
        colour_settings["category_orders"][group_col] = CATEGORY_ORDERS[group_col]
    fig = px.bar(table, x=group_col, y="rate", text="label", custom_data=["patients", "cases"],
                 **colour_settings)
    fig.update_traces(
        textposition="outside", cliponaxis=False,
        hovertemplate="%{x}<br>Hypertension: %{y:.1f}%<br>"
                      "%{customdata[1]:,} of %{customdata[0]:,} patients<extra></extra>")
    fig.add_hline(y=overall_rate, line_dash="dash", line_color=MUTED_COLOUR,
                  annotation_text=f"All selected patients: {overall_rate:.0f}%",
                  annotation_position="top right")
    fig.update_layout(
        xaxis_title=group_label, yaxis_title=f"Patients with hypertension (%) – {outcome_name}",
        yaxis_range=[0, min(100, table["rate"].max() * 1.2 + 5)],
        legend_title_text="", margin=dict(t=30, b=10), height=450)
    return fig


def cramers_v(data: pd.DataFrame, column: str, outcome_col: str = "Hypertension_flag") -> float:
    """Strength of association between a grouping column and hypertension (0 = none, 1 = perfect)."""
    observed = pd.crosstab(data[column], data[outcome_col]).to_numpy(dtype=float)
    expected = observed.sum(axis=1, keepdims=True) * observed.sum(axis=0, keepdims=True) / observed.sum()
    chi2 = ((observed - expected) ** 2 / expected).sum()
    return (chi2 / (observed.sum() * (min(observed.shape) - 1))) ** 0.5


def count_chart(df: pd.DataFrame, column: str, title: str, label: str):
    """Bar chart of how many patients fall into each group of a column, with percentages."""
    counts = df[column].value_counts(sort=False).rename_axis(label).reset_index(name="Patients")
    counts["Share"] = (counts["Patients"] / counts["Patients"].sum() * 100).round(1)
    counts["Label"] = counts.apply(lambda row: f"{row['Patients']:,} ({row['Share']:.0f}%)", axis=1)
    fig = px.bar(counts, x=label, y="Patients", text="Label", title=title,
                 color_discrete_sequence=[MAIN_COLOUR])
    fig.update_traces(textposition="outside", cliponaxis=False,
                      hovertemplate=f"{label}: %{{x}}<br>Patients: %{{y:,}}<extra></extra>")
    fig.update_layout(yaxis_title="Number of patients", margin=dict(t=60, b=10),
                      yaxis_range=[0, counts["Patients"].max() * 1.2])
    return fig


# -----------------------------------
# LOAD THE DATA
# -----------------------------------

if not DATA_PATH.exists():
    st.error(f"Data file not found: {DATA_PATH}. Make sure the repository's data folder is present.")
    st.stop()

df = load_data(DATA_PATH)


# -----------------------------------
# SIDEBAR
# -----------------------------------

st.sidebar.title("🩺 Hypertension Patterns")

page = st.sidebar.radio(
    "Navigation",
    [
        "Data Overview",
        "Explore Risk Factors",
        "Key Findings",
        "About & Limitations",
    ],
)

st.sidebar.caption(
    "Educational tool for clinical staff. Based on 5,000 anonymised patient records."
)


# -----------------------------------
# PAGE 1: DATA OVERVIEW
# -----------------------------------

if page == "Data Overview":

    st.title("Data Overview")
    st.write("**What is our patient population like?**")
    show_disclaimer()

    # Key numbers
    total_patients = len(df)
    rate_us = df["Hypertension_flag"].mean() * 100
    rate_uk = df["Hypertension_NICE_flag"].mean() * 100
    female_share = (df["Gender"] == "Female").mean() * 100

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Patients", f"{total_patients:,}")

    with col2:
        st.metric("Hypertension – dataset (130/80)", f"{rate_us:.1f}%",
                  help="Systolic 130+ or diastolic 80+ mmHg (US ACC/AHA 2017 threshold).")

    with col3:
        st.metric("Hypertension – UK NICE (140/90)", f"{rate_uk:.1f}%",
                  help="Systolic 140+ or diastolic 90+ mmHg (UK NICE clinic threshold).")

    with col4:
        st.metric("Age range", f"{df['Age'].min():.0f}–{df['Age'].max():.0f} years",
                  help=f"Median age {df['Age'].median():.0f} years.")

    st.info(
        f"**Important – two definitions of hypertension.** The dataset labels a patient as "
        f"hypertensive at **130/80 mmHg** (US guidance), which gives **{rate_us:.0f}%**. "
        f"Using the **UK NICE** clinic threshold of **140/90 mmHg**, only **{rate_uk:.0f}%** "
        f"would be classed as hypertensive. Keep this in mind when comparing with UK figures."
    )

    st.write(f"**Gender:** {female_share:.0f}% women, {100 - female_share:.0f}% men.")

    st.divider()

    # Population make-up
    st.subheader("Who is in the dataset?")

    col_left, col_right = st.columns(2)

    with col_left:
        st.plotly_chart(count_chart(df, "Age_Group", "Patients by age group", "Age group"))

    with col_right:
        st.plotly_chart(count_chart(df, "BMI_Category", "Patients by BMI category", "BMI category"))

    col_left, col_right = st.columns(2)

    with col_left:
        st.plotly_chart(count_chart(df, "Salt_Intake", "Patients by salt intake", "Salt intake"))

    with col_right:
        st.plotly_chart(count_chart(df, "Physical_Activity", "Patients by physical activity",
                                    "Physical activity"))

    st.divider()

    # Data quality and preprocessing
    st.subheader("About this data")

    with st.expander("How the data was prepared (click to read)"):
        st.markdown(
            """
            - **All 5,000 patients were kept.** No duplicate records were found.
            - **Alcohol:** 1,368 blank answers (27%) were recorded as **"Non-drinker"**. The survey
              had no "none" option, and this group had the lowest hypertension rate, so blanks most
              likely mean the patient does not drink. This is an assumption.
            - **Other missing values** (under 4% of any column: waist, glucose, cholesterol,
              creatinine, sleep, stress, salt) were filled with the typical value for the
              patient's gender (or the most common answer).
            - **Clinical groups were added**, such as age groups, BMI categories, waist risk
              (separate cut-offs for women and men) and a count of risky lifestyle habits.
            - **Blood pressure readings define hypertension** in this dataset, so they are
              never shown as a "risk factor" in this app.
            - **Units:** glucose and cholesterol are in **mg/dL** (US units). UK labs usually
              report **mmol/L**.
            """
        )


# -----------------------------------
# PAGE 2: EXPLORE RISK FACTORS
# -----------------------------------

elif page == "Explore Risk Factors":

    st.title("Explore Risk Factors")
    st.write("**How does hypertension vary across groups of patients?**")
    show_disclaimer()

    # --- Choices -------------------------------------------------
    col1, col2, col3 = st.columns([2, 1.3, 1.3])

    with col1:
        factor_label = st.selectbox("Choose a risk factor", list(RISK_FACTORS.keys()),
                                    index=list(RISK_FACTORS).index("Salt intake"))
    with col2:
        split_label = st.radio("Compare by", list(SPLIT_OPTIONS.keys()), horizontal=True)
    with col3:
        outcome_label = st.radio("Hypertension definition", list(OUTCOMES.keys()),
                                 help="The dataset's label uses the US threshold (130/80). "
                                      "UK NICE guidance uses 140/90 for clinic readings.")

    factor_col = RISK_FACTORS[factor_label]
    split_col = SPLIT_OPTIONS[split_label]
    outcome_col = OUTCOMES[outcome_label]

    if split_col == factor_col:
        st.info(f"The chart already shows {factor_label.lower()}, so it is not split again.")
        split_col = None

    # --- Filters (sidebar) ----------------------------------------
    st.sidebar.divider()
    st.sidebar.subheader("Filter patients")
    age_range = st.sidebar.slider("Age range (years)", 18, 90, (18, 90))
    genders = st.sidebar.multiselect("Gender", ["Female", "Male"], default=["Female", "Male"])

    selected = df[df["Age"].between(age_range[0], age_range[1]) & df["Gender"].isin(genders)]

    if len(selected) == 0:
        st.error("No patients match these filters. Please widen the age range or select a gender.")
        st.stop()

    overall_rate = selected[outcome_col].mean() * 100
    st.caption(f"Showing **{len(selected):,}** of {len(df):,} patients · "
               f"ages {age_range[0]}–{age_range[1]} · {', '.join(genders)} · "
               f"overall hypertension rate **{overall_rate:.1f}%** ({outcome_label}).")

    if len(selected) < 200:
        st.warning("Fewer than 200 patients are selected, so the patterns below may be unreliable.")

    # --- Chart ----------------------------------------------------
    table = rate_table(selected, factor_col, outcome_col, split_col)
    st.plotly_chart(rate_chart(table, factor_col, factor_label, split_col, overall_rate, outcome_label))

    # --- Plain-English summary -------------------------------------
    by_group = rate_table(selected, factor_col, outcome_col)
    reliable = by_group[by_group["patients"] >= SMALL_GROUP]
    if len(reliable) >= 2:
        highest = reliable.loc[reliable["rate"].idxmax()]
        lowest = reliable.loc[reliable["rate"].idxmin()]
        st.success(
            f"**{factor_label}** – in the selected patients, the hypertension rate is "
            f"highest for **{highest[factor_col]}** ({highest['rate']:.0f}%, {highest['patients']:,} patients) "
            f"and lowest for **{lowest[factor_col]}** ({lowest['rate']:.0f}%, {lowest['patients']:,} patients): "
            f"a gap of **{highest['rate'] - lowest['rate']:.0f} percentage points**."
        )
    st.info(f"**From the analysis:** {FACTOR_NOTES[factor_col]}")

    if (table["patients"] < SMALL_GROUP).any():
        st.caption(f"\\* Fewer than {SMALL_GROUP} patients in this group – interpret with caution.")

    st.caption("These are associations in this patient group, not proof of cause and effect, "
               "and they cannot predict an individual patient's risk.")

    with st.expander("Show the numbers"):
        display_table = table.rename(columns={factor_col: factor_label, "patients": "Patients",
                                              "cases": "With hypertension", "rate": "Rate (%)"})
        st.dataframe(display_table.drop(columns="label"), hide_index=True)


# -----------------------------------
# PAGE 3: KEY FINDINGS
# -----------------------------------

elif page == "Key Findings":

    st.title("Key Findings")
    st.write("**What matters most in this patient population?**")
    show_disclaimer()

    st.subheader("Five key takeaways")
    st.markdown(
        """
        1. **Age is the strongest single factor.** Hypertension rises from 17% of patients aged
           18–39 to 66% of those aged 75+.
        2. **Salt and physical activity are the strongest modifiable factors.** Rates rise from
           18% (low salt) to 54% (very high salt), and fall from 49% (sedentary) to 19% (active).
           Both patterns hold after allowing for age.
        3. **Risky habits add up, at every age.** Patients with none of five risky habits have a
           17% rate; those with four or more have 63%.
        4. **Waist size adds information to BMI.** Obese patients with a very high waist have a
           higher rate (51%) than obese patients without (40%).
        5. **Men have higher rates than women** (43% vs 27%) at every age, and alcohol shows a
           steady rise with drinking level in both.
        """
    )

    st.divider()

    # Ranking of risk factors
    st.subheader("Which factors are most strongly linked to hypertension?")
    ranking = pd.DataFrame(
        [{"Risk factor": label, "Strength": cramers_v(df, column)} for label, column in RISK_FACTORS.items()
         if column != "BMI_Waist_Agreement"]
    ).sort_values("Strength")
    fig = px.bar(ranking, x="Strength", y="Risk factor", orientation="h", text=ranking["Strength"].round(2),
                 color_discrete_sequence=[MAIN_COLOUR])
    fig.update_traces(textposition="outside", cliponaxis=False,
                      hovertemplate="%{y}<br>Strength (Cramér's V): %{x:.2f}<extra></extra>")
    fig.update_layout(xaxis_title="Strength of association (Cramér's V: 0 = none, higher = stronger)",
                      yaxis_title="", height=520, margin=dict(t=10, b=10),
                      xaxis_range=[0, ranking["Strength"].max() * 1.15])
    st.plotly_chart(fig)
    st.caption("Cramér's V compares factors on one scale. Roughly: 0.1 = weak, 0.2 = moderate, "
               "0.3+ = fairly strong. All factors shown are statistically significant (p < 0.001).")

    st.divider()

    # Age x lifestyle heatmap
    st.subheader("How age and lifestyle combine")
    grid = (df.groupby(["Lifestyle_Risk_Group", "Age_Group"], observed=True)["Hypertension_flag"]
              .agg(rate="mean", patients="size"))
    rate_grid = grid["rate"].unstack().mul(100).round(0)
    count_grid = grid["patients"].unstack()
    for table in (rate_grid, count_grid):
        table.index = table.index.astype(str)
        table.columns = table.columns.astype(str)
    cell_text = rate_grid.astype(int).astype(str) + "%<br>n=" + count_grid.astype(str)
    cell_text = cell_text.where(count_grid >= SMALL_GROUP, cell_text + "*")

    heatmap = px.imshow(rate_grid, color_continuous_scale=["#eaf2fc", MAIN_COLOUR, "#0d3b73"],
                        zmin=0, zmax=100, aspect="auto",
                        labels=dict(x="Age group (years)", y="Number of risky lifestyle habits",
                                    color="Hypertension (%)"))
    heatmap.update_traces(text=cell_text.values, texttemplate="%{text}",
                          hovertemplate="Age %{x}, %{y} habits<br>Hypertension: %{z:.0f}%<extra></extra>")
    heatmap.update_layout(height=430, margin=dict(t=10, b=10))
    st.plotly_chart(heatmap)
    st.caption(f"* Fewer than {SMALL_GROUP} patients – interpret with caution. "
               "Risky habits: high or very high salt, sedentary, heavy drinking, current smoking, "
               "high or very high stress.")
    st.success("Even among patients aged 18–39, those with four or more risky habits have a higher "
               "rate (45%) than the clinic average (35%). Lifestyle advice is relevant at every age.")


# -----------------------------------
# PAGE 4: ABOUT & LIMITATIONS
# -----------------------------------

elif page == "About & Limitations":

    st.title("About & Limitations")
    show_disclaimer()

    st.subheader("About this app")
    st.markdown(
        """
        This app was built for GPs and practice nurses to **explore and understand hypertension
        patterns** in a primary care population of **5,000 anonymised patients**. It supports
        education and service planning (for example, deciding where lifestyle advice could have
        the most impact). It is **not** a diagnostic or prediction tool.
        """
    )

    st.subheader("Limitations to keep in mind")
    st.markdown(
        """
        - **Associations, not causes.** The data is a single snapshot, so it shows which factors
          go together, not what causes hypertension.
        - **Single readings.** A real diagnosis needs repeated clinic readings or home/ambulatory
          monitoring; one reading can be affected by things like "white coat" anxiety.
        - **US threshold.** The dataset labels hypertension at 130/80 mmHg. UK NICE guidance uses
          140/90 for clinic readings, which would classify far fewer patients (12% instead of 35%).
          Use the switch on the *Explore Risk Factors* page to compare.
        - **Assumption about alcohol.** Blank alcohol answers (27%) were treated as non-drinkers.
        - **Filled-in values.** Under 4% of some measurements were missing and filled with the
          typical value for the patient's gender.
        - **Self-reported lifestyle.** Salt, activity, alcohol, smoking, stress and sleep are
          self-reported and may be inaccurate.
        - **Small groups.** Some groups have few patients (marked with *), so their rates are unreliable.
        - **One factor at a time.** Most charts look at one or two factors together; other
          differences between groups (such as age) can partly explain a pattern.
        - **Units.** Glucose and cholesterol are in mg/dL (US units), not the mmol/L used by UK labs.
        """
    )

    st.subheader("Data source and method")
    st.markdown(
        """
        The analysis behind this app (data cleaning, statistics and charts) is in the project
        notebook in this repository. Source code: `app.py`. Data: `data/processed/hypertension_cleaned.csv`.
        """
    )

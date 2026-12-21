# Hypertension Patterns in a Primary Care Population

**CMP7005 Programming for Data Analysis – PRAC1** · Student ID: **st20366492**

This project analyses a dataset of **5,000 anonymised patients** to understand how age, lifestyle and body measurements relate to hypertension (high blood pressure). It includes a full data analysis in a Jupyter notebook and an interactive **Streamlit app** that lets clinical staff (GPs and practice nurses) explore the patterns for themselves.

> ⚠️ **Educational tool – not for diagnosis.** The analysis and the app describe patterns across a group of patients. They must not be used to diagnose, predict or make treatment decisions for individual patients.

---

## Research questions

1. **RQ1.** How do systolic blood pressure, diastolic blood pressure and hypertension rates change with age?
2. **RQ2.** What is the relationship between alcohol consumption and blood pressure?
3. **RQ3.** How are BMI and waist circumference associated with hypertension, and does this association differ between female and male patients?

---

## Repository structure

```
st20366492-CMP7005-PRAC1/
├── st20366492_hypertension_data_analysis.ipynb   # Main notebook: Tasks 1, 2 and 4
├── app.py                                         # Streamlit app (Task 3)
├── requirements.txt                               # Python packages needed to run the app
├── .streamlit/
│   └── config.toml                                # App colour theme
├── data/
│   ├── raw/
│   │   └── hypertension_dataset_5000.csv          # Original dataset (unchanged)
│   └── processed/
│       └── hypertension_cleaned.csv               # Cleaned dataset used by the app
├── figures/                                       # Figures 1–14 from the analysis (PNG)
├── .gitignore
└── README.md
```

---

## How to run the app

### Option 1 – GitHub Codespaces (no installation needed)

1. On this repository page, click the green **`<> Code`** button → **Codespaces** → **Create codespace on main**.
2. In the terminal, run:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   streamlit run app.py
   ```
3. Click **Open in Browser** when the pop-up appears.

### Option 2 – On your own computer

Requires Python 3.10 or later.

```bash
git clone https://github.com/AmostheGr8/st20366492-CMP7005-PRAC1.git
cd st20366492-CMP7005-PRAC1
python -m venv .venv
source .venv/bin/activate        # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens in your browser at `http://localhost:8501`.

### The notebook

Open `st20366492_hypertension_data_analysis.ipynb` in Google Colab or Jupyter and choose **Run all**. The notebook loads the raw data, cleans it, saves the processed CSV and recreates all figures.

---

## The Streamlit app

The app has four pages, each with a non-diagnostic warning:

| Page | What it shows |
|---|---|
| **Data Overview** | Key numbers (patients, hypertension rates under both definitions, age range), the make-up of the population, and how the data was prepared. |
| **Explore Risk Factors** | Choose one of 15 risk factors, compare by gender or age group, switch between the US and UK definitions of hypertension, and filter by age and gender. Includes a plain-English summary, a note from the analysis and the underlying numbers. |
| **Key Findings** | Five key takeaways, a ranking of risk factors by strength of association (Cramér's V), and a heatmap of age combined with lifestyle habits. |
| **About & Limitations** | The purpose of the app and nine limitations to keep in mind. |

Built with **Streamlit**, **pandas** and **Plotly**.

---

## Key data decisions

- **Two definitions of hypertension.** The dataset labels a patient as hypertensive when systolic ≥ 130 or diastolic ≥ 80 mmHg (US ACC/AHA 2017 guideline), giving **35.0%**. The UK NICE clinic threshold of 140/90 mmHg gives only **12.1%**. The app shows both.
- **Blood pressure is never used as a risk factor.** Because the hypertension label is defined directly from the blood pressure readings, using them as "predictors" would be data leakage. They are treated only as outcomes.
- **Blank alcohol answers → "Non-drinker".** 1,368 answers (27.4%) were blank. The survey had no "none" option and this group had the lowest hypertension rate, so blanks most likely mean the patient does not drink. This is an assumption and is stated in the app.
- **Other missing values** (all under 4% per column) were filled with the gender-specific median (numeric) or the most common answer (categorical), so all 5,000 patients were kept.
- **Clinical groupings were added**, including age groups, BMI categories, sex-specific waist risk (women 80/88 cm, men 94/102 cm), glucose and cholesterol categories, and a count of risky lifestyle habits.
- **Units:** glucose and cholesterol are in mg/dL (US units); UK laboratories usually report mmol/L.

---

## Main findings

1. **Age is the strongest single factor:** hypertension rises from 17% (ages 18–39) to 66% (75+).
2. **Salt intake and physical activity are the strongest modifiable factors**, and both patterns hold after allowing for age.
3. **Risky habits add up at every age:** 17% with none of five risky habits vs 63% with four or more.
4. **Waist size adds information beyond BMI:** obese patients with a very high waist have a higher rate (51%) than obese patients without (40%).
5. **Men have higher rates than women** (43% vs 27%) in every age group; alcohol shows a steady rise with drinking level in both.

All findings are associations in a single snapshot of data, not evidence of cause and effect.

---

## Limitations

The data is cross-sectional (one point in time), lifestyle measures are self-reported, a real diagnosis requires repeated readings, some groups are small, and the blank-alcohol assumption may not hold for every patient. See the **About & Limitations** page of the app for the full list.

---

## Data source

`hypertension_dataset_5000.csv` – provided by the university through the module's Moodle page.

## Acknowledgement of AI assistance

I acknowledge the use of AI in this project. Claude (Anthropic) was used as a support tool for guidance on Python and Streamlit code, debugging, the visual design of the app and drafting this README. All AI suggestions were reviewed, tested and adapted by me, and I am responsible for the final analysis, decisions and interpretations.

# 🌍 Global Health Data Analyzer

An interactive web dashboard built with **Python** and **Streamlit** that analyzes WHO Global Health Observatory data using core statistical techniques from a Probability & Statistics course.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.55-red)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 📌 Features

| Page | Statistical Concepts Covered |
|------|------------------------------|
| **Exploratory Data Analysis** | Histograms, Box Plots, Scatter Plots, Choropleth Maps |
| **Correlation & Regression** | Pearson & Spearman Correlation Matrix, Multiple Linear Regression (OLS) |
| **ANOVA & Hypothesis Testing** | One-Way ANOVA, Two-Way ANOVA, F-Test, P-Value Interpretation |

## 📊 Dataset

Data is pulled **directly from the WHO Global Health Observatory (GHO) OData API**, covering **207 countries** from **2000–2024** with 14 health, economic, and social indicators including:

- Life expectancy (both sexes, male, female)
- Adult mortality rate
- Infant mortality rate
- Alcohol consumption
- BMI / overweight prevalence
- Immunization coverage (measles, polio, diphtheria)
- Health expenditure (% of GDP)
- Physicians density

## 🚀 Getting Started

### Prerequisites
- Python 3.10+

### Installation

```bash
git clone https://github.com/advik1869/Prob_Stats_project.git
cd Prob_Stats_project

python3 -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

### Download Data from WHO

```bash
python3 download_data.py
```

### Run the App

```bash
streamlit run app.py
```

Then open [http://localhost:8501](http://localhost:8501) in your browser.

## 📂 Project Structure

```
health_data_analyzer/
├── app.py                          # Main landing page
├── pages/
│   ├── 1_Exploratory_Data_Analysis.py
│   ├── 2_Correlation_&_Regression.py
│   └── 3_ANOVA_&_Hypothesis_Testing.py
├── download_data.py                # WHO GHO API data downloader
├── WHO_Life_Expectancy.csv         # Raw dataset (auto-downloaded)
├── Cleaned_Life_Expectancy.csv     # Cleaned dataset
├── requirements.txt
└── README.md
```

## 🧪 Statistical Methods Used

- **Measures of Central Tendency & Dispersion** — via EDA histograms and box plots
- **Pearson & Spearman Rank Correlation** — interactive heatmap
- **Multiple Linear Regression (OLS)** — with R², Adjusted R², F-statistic, P-values, and regression equation
- **One-Way ANOVA** — testing significance across categorical groups
- **Two-Way ANOVA** — testing interaction effects between two categorical factors

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgements

- **World Health Organization (WHO)** — GHO OData API for the health data
- **Streamlit** — interactive web framework
- **Statsmodels & SciPy** — statistical computation engines

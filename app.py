import streamlit as st

from ui_helpers import (
    apply_shared_styles,
    categorical_columns,
    dataset_overview,
    hero,
    load_data,
    metric_tile,
    render_navbar,
)


st.set_page_config(
    page_title="Global Health Data Analyzer",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

apply_shared_styles()
render_navbar()
df = load_data()

guide_options = [
    "life_expectancy",
    "life_expectancy_male",
    "adult_mortality",
    "infant_deaths",
    "health_expenditure_gdp",
    "physicians_density",
    "bmi_overweight",
    "alcohol",
    "measles_immunization",
    "polio",
    "diphtheria",
]
explanations = {
    "life_expectancy": "Average number of years a person is expected to live (overall population). This is the main outcome used across the project.",
    "life_expectancy_male": "Average number of years a male is expected to live at birth. Highly correlated with overall life expectancy.",
    "adult_mortality": "Probability of dying between ages 15 and 60 per 1000 population. Higher values usually indicate worse population health.",
    "infant_deaths": "Number of infant deaths per 1,000 live births in the population. Higher values push overall life expectancy down.",
    "health_expenditure_gdp": "Current health expenditure as a percentage of GDP. It reflects how much of the economy is invested in healthcare infrastructure.",
    "physicians_density": "Number of physicians per 10,000 population. Higher density usually means better access to medical care.",
    "bmi_overweight": "Prevalence of overweight adults (BMI ≥ 25). It can reflect nutrition patterns, although it should be interpreted carefully.",
    "alcohol": "Total alcohol per capita consumption (litres of pure alcohol). Can reflect lifestyle patterns linked to health outcomes.",
    "measles_immunization": "Measles immunization coverage among 1-year-olds (%). Indicates the strength of a country's routine pediatric vaccination program.",
    "polio": "Polio (Pol3) immunization coverage among 1-year-olds (%). Another strong indicator of childhood healthcare access.",
    "diphtheria": "Diphtheria tetanus toxoid and pertussis (DTP3) immunization coverage among 1-year-olds (%). A standard metric for global health system performance.",
}

hero(
    "Global Health Statistics Analyzer",
    "A guided Probability and Statistics project built on WHO Global Health Observatory data (2000–2024). Start here to understand what the data contains, why each analysis page matters, and where to explore next.",
)

st.markdown(
    """
    <div class="section-shell">
        <div class="section-heading">
            <div>
                <div class="eyebrow">Landing Page</div>
                <h3>Start with orientation, then move into the data</h3>
                <p>The first view is designed to explain the dataset quickly, define the key variables, and make the next analytical step obvious.</p>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

intro_left, intro_right = st.columns([1.2, 0.95], gap="large")

with intro_left:
    st.markdown(
        """
        <div class="landing-panel">
            <div class="eyebrow">Orientation</div>
            <h3>How to move through the project</h3>
            <div class="lead-copy">Use this page as a guided entry point before opening the dedicated analysis pages.</div>
            <div class="page-path">
                <div class="page-step">
                    <div class="page-step-index">1</div>
                    <div><strong>Scan the headline metrics</strong><span>Use the summary cards to understand scale, coverage, and the main health outcome.</span></div>
                </div>
                <div class="page-step">
                    <div class="page-step-index">2</div>
                    <div><strong>Use the variable guide</strong><span>Read a short explanation before interpreting plots or statistical relationships.</span></div>
                </div>
                <div class="page-step">
                    <div class="page-step-index">3</div>
                    <div><strong>Open the next analysis page</strong><span>EDA helps with patterns, Regression helps with prediction, and ANOVA helps with group comparison.</span></div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with intro_right:
    st.markdown(
        """
        <div class="landing-panel">
            <div class="eyebrow">Variable Guide</div>
            <h3>Choose a variable to explain</h3>
            <div class="lead-copy">A quick glossary for the indicators that appear most often across the app. Pick one below to see a plain-language definition.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<div class="field-label">Select a variable</div>', unsafe_allow_html=True)
    guide_var = st.selectbox("Select a variable", guide_options, label_visibility="collapsed")
    st.markdown(f'<div class="guide-copy">{explanations[guide_var]}</div>', unsafe_allow_html=True)

overview = dataset_overview(df)
latest_year = int(df["year"].max())
latest = df[df["year"] == latest_year]
top_country = latest.nlargest(1, "life_expectancy")[["country", "life_expectancy"]].iloc[0]
lowest_country = latest.nsmallest(1, "life_expectancy")[["country", "life_expectancy"]].iloc[0]

st.markdown(
    """
    <div class="section-shell">
        <div class="section-heading">
            <div>
                <div class="eyebrow">Dataset Snapshot</div>
                <h3>What stands out right away</h3>
                <p>The landing page now surfaces the size of the dataset first, then grounds that overview with a few immediate signals from the latest year.</p>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
col1, col2, col3, col4 = st.columns(4, gap="medium")
with col1:
    metric_tile("Countries", overview["countries"], "Distinct countries represented in the dataset")
with col2:
    metric_tile("Time span", overview["time_span"], "Years available for each country")
with col3:
    metric_tile("Average life expectancy", overview["avg_life"], "Overall mean across all rows")
with col4:
    metric_tile("Variables", overview["variables"], "Health, economic, and social indicators")

chips = [
    f"Highest in {latest_year}: {top_country['country']} ({top_country['life_expectancy']:.1f} years)",
    f"Lowest in {latest_year}: {lowest_country['country']} ({lowest_country['life_expectancy']:.1f} years)",
]
for chip in chips:
    st.markdown(f'<span class="insight-chip">{chip}</span>', unsafe_allow_html=True)

st.markdown(
    """
    <div class="section-shell">
        <div class="section-heading">
            <div>
                <div class="eyebrow">Explore</div>
                <h3>Preview the dataset and decide where to go next</h3>
                <p>Filter the raw data only if you want to inspect records directly. The right panel summarizes the purpose of each downstream page.</p>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
left, right = st.columns([1.3, 1], gap="large")

with left:
    st.markdown(
        """
        <div class="flow-note">
            <strong>Raw data preview</strong>
            <span>Use the filter below to inspect rows by year before moving into deeper analysis.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    year_options = ["All years"] + sorted(df["year"].unique().tolist(), reverse=True)
    selected_year = st.selectbox("Filter by year", year_options)

    filtered = df.copy()
    if selected_year != "All years":
        filtered = filtered[filtered["year"] == selected_year]

    st.markdown(
        """
        <div class="flow-note">
            <strong>Recommended flow</strong>
            <span>Start with EDA for distributions and outliers, continue to Regression for prediction, and use ANOVA when you want to compare categories.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.dataframe(filtered, use_container_width=True, height=360)

with right:
    st.markdown(
        """
        <div class="landing-panel">
            <div class="eyebrow">Analysis Pages</div>
            <h3>What each page helps you answer</h3>
            <div class="page-path">
                <div class="page-step">
                    <div class="page-step-index">E</div>
                    <div><strong>EDA</strong><span>Find skew, spread, outliers, and broad visual patterns before formal testing.</span></div>
                </div>
                <div class="page-step">
                    <div class="page-step-index">R</div>
                    <div><strong>Correlation & Regression</strong><span>Measure how variables move together and estimate life expectancy from several predictors.</span></div>
                </div>
                <div class="page-step">
                    <div class="page-step-index">A</div>
                    <div><strong>ANOVA & Hypothesis Testing</strong><span>Check whether differences between groups are statistically meaningful.</span></div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

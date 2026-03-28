from pathlib import Path

import pandas as pd
import numpy as np
import statsmodels.api as sm
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from scipy import stats


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "Global-Health-Data-Analyzer.pptx"

BG = RGBColor(245, 248, 252)
INK = RGBColor(31, 41, 55)
MUTED = RGBColor(71, 85, 105)
ACCENT = RGBColor(29, 78, 216)
ACCENT_SOFT = RGBColor(219, 234, 254)
SUCCESS = RGBColor(15, 118, 110)


def load_metrics():
    df = pd.read_csv(ROOT / "Cleaned_Life_Expectancy.csv")

    latest_year = int(df["year"].max())
    latest = df[df["year"] == latest_year].copy()

    top_country = latest.nlargest(1, "life_expectancy")[["country", "life_expectancy"]].iloc[0]
    bottom_country = latest.nsmallest(1, "life_expectancy")[["country", "life_expectancy"]].iloc[0]

    # Create spending_level for ANOVA
    df["spending_level"] = pd.qcut(df["health_expenditure_gdp"], q=3,
                                    labels=["Low", "Medium", "High"], duplicates="drop")
    spending_means = latest.copy()
    spending_means["spending_level"] = pd.qcut(spending_means["health_expenditure_gdp"], q=3,
                                                labels=["Low", "Medium", "High"], duplicates="drop")
    spending_group = spending_means.groupby("spending_level")["life_expectancy"].mean().sort_values(ascending=False)

    corr = (
        df.select_dtypes("number")
        .corr(numeric_only=True)["life_expectancy"]
        .drop("life_expectancy")
        .sort_values(key=lambda s: s.abs(), ascending=False)
    )

    numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
    predictors = [
        col for col in ["adult_mortality", "health_expenditure_gdp", "physicians_density", "bmi_overweight", "measles_immunization"]
        if col in numeric_columns
    ]
    model_df = df[["life_expectancy"] + predictors].dropna()
    X = sm.add_constant(model_df[predictors])
    y = model_df["life_expectancy"]
    model = sm.OLS(y, X).fit()

    groups = [grp["life_expectancy"].dropna().values for _, grp in df.groupby("spending_level")]
    anova_f, anova_p = stats.f_oneway(*groups)

    return {
        "df": df,
        "latest_year": latest_year,
        "latest": latest,
        "top_country": top_country,
        "bottom_country": bottom_country,
        "spending_group": spending_group,
        "corr": corr,
        "predictors": predictors,
        "model_df": model_df,
        "model": model,
        "anova_f": anova_f,
        "anova_p": anova_p,
    }


def add_background(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG


def add_title(slide, title, subtitle=None):
    title_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.45), Inches(11.6), Inches(0.8))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = INK
    if subtitle:
        sub_box = slide.shapes.add_textbox(Inches(0.65), Inches(1.2), Inches(10.8), Inches(0.6))
        sp = sub_box.text_frame.paragraphs[0]
        sp.text = subtitle
        sp.font.size = Pt(12)
        sp.font.color.rgb = MUTED


def add_bullets(slide, left, top, width, height, bullets, font_size=20):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    for idx, bullet in enumerate(bullets):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = bullet
        p.level = 0
        p.font.size = Pt(font_size)
        p.font.color.rgb = INK
        p.space_after = Pt(9)
        p.bullet = True
    return box


def add_kpi_card(slide, left, top, width, height, label, value, note):
    shape = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(255, 255, 255)
    shape.line.color.rgb = ACCENT_SOFT
    tf = shape.text_frame
    tf.clear()
    p1 = tf.paragraphs[0]
    p1.text = label
    p1.font.size = Pt(12)
    p1.font.bold = True
    p1.font.color.rgb = MUTED
    p2 = tf.add_paragraph()
    p2.text = value
    p2.font.size = Pt(24)
    p2.font.bold = True
    p2.font.color.rgb = ACCENT
    p3 = tf.add_paragraph()
    p3.text = note
    p3.font.size = Pt(11)
    p3.font.color.rgb = MUTED


def add_footer(slide, text):
    box = slide.shapes.add_textbox(Inches(0.6), Inches(6.75), Inches(11.6), Inches(0.3))
    p = box.text_frame.paragraphs[0]
    p.text = text
    p.font.size = Pt(10)
    p.font.color.rgb = MUTED
    p.alignment = PP_ALIGN.RIGHT


def add_column_chart(slide, left, top, width, height, title, categories, values):
    data = CategoryChartData()
    data.categories = categories
    data.add_series(title, values)
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, left, top, width, height, data
    ).chart
    chart.has_legend = False
    chart.value_axis.has_major_gridlines = True
    chart.value_axis.tick_labels.font.size = Pt(10)
    chart.category_axis.tick_labels.font.size = Pt(10)
    chart.chart_title.has_text_frame = True
    chart.chart_title.text_frame.text = title
    chart.chart_title.text_frame.paragraphs[0].font.size = Pt(14)
    chart.chart_title.text_frame.paragraphs[0].font.bold = True
    chart.series[0].format.fill.solid()
    chart.series[0].format.fill.fore_color.rgb = ACCENT
    chart.series[0].format.line.color.rgb = ACCENT
    return chart


def build_presentation(m):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    df = m["df"]
    latest_year = m["latest_year"]

    # ── Slide 1 – Title ──
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    band = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, prs.slide_width, Inches(1.8))
    band.fill.solid()
    band.fill.fore_color.rgb = ACCENT
    band.line.fill.background()
    title = slide.shapes.add_textbox(Inches(0.75), Inches(1.15), Inches(11.5), Inches(1.3))
    p = title.text_frame.paragraphs[0]
    p.text = "Global Health Data Analyzer"
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)
    sub = title.text_frame.add_paragraph()
    sub.text = "Probability and Statistics Final Project Presentation"
    sub.font.size = Pt(14)
    sub.font.color.rgb = RGBColor(235, 245, 255)
    add_bullets(
        slide, Inches(0.8), Inches(2.35), Inches(6.2), Inches(2.3),
        [
            "Interactive Streamlit dashboard built on WHO Global Health Observatory data",
            "Demonstrates EDA, correlation, multiple linear regression, and ANOVA",
            "Data sourced directly from the WHO GHO OData API (2000–2024)",
        ],
        font_size=18,
    )
    add_kpi_card(slide, Inches(7.8), Inches(2.5), Inches(2.0), Inches(1.4),
                 "Countries", f"{df['country'].nunique()}", "Unique countries analyzed")
    add_kpi_card(slide, Inches(9.95), Inches(2.5), Inches(2.0), Inches(1.4),
                 "Rows", f"{len(df):,}", "Usable observations")
    add_kpi_card(slide, Inches(7.8), Inches(4.1), Inches(2.0), Inches(1.4),
                 "Years", f"{int(df['year'].min())}–{latest_year}", "Time range covered")
    add_kpi_card(slide, Inches(9.95), Inches(4.1), Inches(2.0), Inches(1.4),
                 "Variables", f"{df.shape[1]}", "Health and social indicators")
    add_footer(slide, "Data: WHO Global Health Observatory API")

    # ── Slide 2 – Project Goal ──
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "Project Goal", "What problem the dashboard solves")
    add_bullets(
        slide, Inches(0.8), Inches(1.8), Inches(5.8), Inches(4.8),
        [
            "Understand how health, economic, and immunization variables relate to life expectancy.",
            "Present Probability and Statistics concepts through an interactive, user-friendly interface.",
            "Help users move from raw data to evidence-based interpretation without needing to code.",
        ],
        font_size=20,
    )
    add_bullets(
        slide, Inches(6.9), Inches(1.8), Inches(5.4), Inches(4.8),
        [
            "Landing page for context and dataset overview",
            "EDA page for distributions, outliers, and relationships",
            "Regression page for predictive modeling and scenario analysis",
            "ANOVA page for testing group differences statistically",
        ],
        font_size=18,
    )

    # ── Slide 3 – Dataset Snapshot ──
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "Dataset Snapshot", "WHO Global Health Observatory data used in the app")

    avg_le = round(df["life_expectancy"].mean(), 1)
    add_kpi_card(slide, Inches(0.8), Inches(1.8), Inches(2.5), Inches(1.5),
                 "Average life expectancy", f"{avg_le} years", "Overall mean across all rows")
    add_kpi_card(slide, Inches(3.55), Inches(1.8), Inches(2.5), Inches(1.5),
                 f"Highest in {latest_year}",
                 f"{m['top_country']['country']}: {m['top_country']['life_expectancy']:.1f}",
                 "Highest observed value")
    add_kpi_card(slide, Inches(6.3), Inches(1.8), Inches(2.5), Inches(1.5),
                 f"Lowest in {latest_year}",
                 f"{m['bottom_country']['country']}: {m['bottom_country']['life_expectancy']:.1f}",
                 "Lowest observed value")
    gap_value = m["spending_group"].iloc[0] - m["spending_group"].iloc[-1]
    add_kpi_card(slide, Inches(9.05), Inches(1.8), Inches(2.5), Inches(1.5),
                 f"Spending gap in {latest_year}", f"{gap_value:.1f} years",
                 "High vs low health spending")
    add_bullets(
        slide, Inches(0.9), Inches(3.7), Inches(5.6), Inches(2.4),
        [
            "The dataset combines mortality, immunization, health expenditure, and lifestyle indicators from the WHO GHO API.",
            "It covers 207 countries over 25 years, broad enough for descriptive analysis, prediction, and hypothesis testing.",
        ],
        font_size=18,
    )
    add_column_chart(
        slide, Inches(6.65), Inches(3.2), Inches(5.5), Inches(3.0),
        f"Life expectancy by health spending level ({latest_year})",
        [str(x) for x in m["spending_group"].index.tolist()],
        [float(x) for x in m["spending_group"].values.tolist()],
    )

    # ── Slide 4 – Definitions of Outcomes & Variables ──
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "Definitions of Key Outcomes & Predictors", "Understanding the metrics used in our analysis")
    add_bullets(
        slide, Inches(0.8), Inches(1.8), Inches(11.6), Inches(4.8),
        [
            "Life Expectancy (Target Outcome): The average number of years a person is expected to live based on current mortality rates. This serves as the primary gauge of a population's overall health.",
            "Health Expenditure (% GDP): The proportion of a nation's Gross Domestic Product spent on healthcare goods and services. A measure of economic commitment.",
            "Adult Mortality: The probability of dying between 15 and 60 years of age per 1,000 population.",
            "Physicians Density: Number of medical doctors per 10,000 population, reflecting healthcare access.",
            "Immunization Coverage: The percentage of children receiving key vaccines (e.g., Measles, Polio), representing preventative health infrastructure."
        ],
        font_size=18,
    )

    # ── Slide 5 – System Workflow ──
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "System Workflow", "How the application is structured")
    add_bullets(
        slide, Inches(0.8), Inches(1.7), Inches(11.6), Inches(4.8),
        [
            "Data acquisition: WHO GHO OData API is queried for 17 indicators, merged and cleaned into a single CSV.",
            "Landing page: introduces the dataset, key variables, and project navigation.",
            "EDA module: shows histograms, box plots, scatter plots, and a choropleth map.",
            "Correlation and regression module: quantifies relationships and builds an OLS prediction model with a scenario simulator.",
            "ANOVA module: tests whether categorical groups differ significantly in life expectancy or other metrics.",
        ],
        font_size=20,
    )

    # ── Slide 6 – EDA Insights ──
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "EDA Insights", "What the first analysis stage reveals")
    corr = m["corr"]
    # Exclude life_expectancy_male from chart (too obvious of a correlation)
    corr_chart = corr.drop("life_expectancy_male", errors="ignore").head(6)
    add_column_chart(
        slide, Inches(0.75), Inches(1.85), Inches(6.3), Inches(3.8),
        "Top correlations with life expectancy",
        [name.replace("_", " ").title() for name in corr_chart.index.tolist()],
        [float(v) for v in corr_chart.values.tolist()],
    )

    top_corr = corr.index[0]
    top_corr_val = corr.iloc[0]
    second_corr = corr.index[1]
    second_corr_val = corr.iloc[1]
    add_bullets(
        slide, Inches(7.3), Inches(1.9), Inches(5.2), Inches(4.9),
        [
            f"{top_corr.replace('_', ' ').capitalize()} has the strongest correlation with life expectancy ({top_corr_val:.3f}).",
            f"{second_corr.replace('_', ' ').capitalize()} also shows a very strong relationship ({second_corr_val:.3f}).",
            "This table helps identify which variables are worth carrying into regression and hypothesis testing.",
            "Visual EDA prevents us from making assumptions about underlying data spread without verifying."
        ],
        font_size=16,
    )

    # ── Slide 7 – Regression Model ──
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "Regression Model", "Multiple Linear Regression for life expectancy prediction")
    model = m["model"]
    add_kpi_card(slide, Inches(0.8), Inches(1.7), Inches(2.3), Inches(1.3),
                 "Rows used", f"{len(m['model_df']):,}", "Model training rows")
    add_kpi_card(slide, Inches(3.3), Inches(1.7), Inches(2.1), Inches(1.3),
                 "R-squared", f"{model.rsquared:.3f}", "Explained variation")
    add_kpi_card(slide, Inches(5.6), Inches(1.7), Inches(2.1), Inches(1.3),
                 "Adj. R-squared", f"{model.rsquared_adj:.3f}", "Adjusted for predictors")
    add_kpi_card(slide, Inches(7.9), Inches(1.7), Inches(2.6), Inches(1.3),
                 "Model p-value", f"{model.f_pvalue:.2e}", "Overall significance")

    # Find the strongest predictor
    sig_preds = {p: model.params[p] for p in m["predictors"] if model.pvalues[p] < 0.05}
    if sig_preds:
        strongest = max(sig_preds, key=lambda k: abs(sig_preds[k]))
        strongest_coef = sig_preds[strongest]
        strongest_dir = "raises" if strongest_coef > 0 else "lowers"
        strongest_bullet = f"A one-unit increase in {strongest.replace('_', ' ')} {strongest_dir} predicted life expectancy by about {abs(strongest_coef):.3f} years."
    else:
        strongest_bullet = "No individual predictor reached statistical significance at the 0.05 level."

    predictors_str = ", ".join([p.replace('_', ' ') for p in m["predictors"]][:5]) + (" and others." if len(m["predictors"]) > 5 else ".")
    add_bullets(
        slide, Inches(0.85), Inches(3.35), Inches(11.0), Inches(2.8),
        [
            f"Predictors used include: {predictors_str}",
            strongest_bullet,
            "All selected predictors are statistically significant in this model." if all(model.pvalues[p] < 0.05 for p in m["predictors"]) else "Not all predictors are statistically significant at the 0.05 level.",
        ],
        font_size=17,
    )

    # ── Slide 8 – ANOVA Findings ──
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "ANOVA Findings", "Testing whether group differences are statistically meaningful")
    add_column_chart(
        slide, Inches(0.8), Inches(1.9), Inches(5.8), Inches(3.2),
        "Life expectancy by health spending level",
        [str(x) for x in m["spending_group"].index.tolist()],
        [float(x) for x in m["spending_group"].values.tolist()],
    )
    add_kpi_card(slide, Inches(7.0), Inches(1.95), Inches(2.2), Inches(1.4),
                 "F-statistic", f"{m['anova_f']:.2f}", "One-way ANOVA on spending level")
    add_kpi_card(slide, Inches(9.4), Inches(1.95), Inches(2.4), Inches(1.4),
                 "P-value", f"{m['anova_p']:.2e}", "Strong statistical significance")
    add_bullets(
        slide, Inches(6.9), Inches(3.8), Inches(5.1), Inches(2.4),
        [
            f"High-spending countries average {m['spending_group'].iloc[0]:.1f} years of life expectancy.",
            f"Low-spending countries average {m['spending_group'].iloc[-1]:.1f} years of life expectancy.",
            "Because the p-value is far below 0.05, we reject the null hypothesis and conclude that spending groups differ significantly." if m["anova_p"] < 0.05 else "The p-value is above 0.05, so group differences are not statistically significant.",
        ],
        font_size=18,
    )

    # ── Slide 9 – Real-World Utility ──
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "Real-World Utility", "Why this analysis matters beyond the classroom")
    add_bullets(
        slide, Inches(0.85), Inches(1.8), Inches(11.2), Inches(4.8),
        [
            "Resource Allocation: Helps policymakers identify whether increasing health expenditure or improving immunization yields greater gains in life expectancy.",
            "Benchmarking: Allows developing nations to compare their trajectories against similarly funded countries.",
            "Crisis Identification: Highlights severe outliers (e.g., extremely low life expectancy despite moderate spending) indicating systemic healthcare failures.",
            "Public Awareness: Translates complex global health statistics into accessible, interactive dashboards for educational and journalistic purposes.",
        ],
        font_size=20,
    )

    # ── Slide 10 – Key Findings ──
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "Key Findings", "Primary conclusions drawn from the dataset")
    add_bullets(
        slide, Inches(0.85), Inches(1.8), Inches(11.1), Inches(4.6),
        [
            "Strong correlations exist: Adult mortality (negative) and Physician Density (positive) show the strongest linear associations with Life Expectancy.",
            "Regression predictive power: The multiple linear regression model successfully explains a massive portion of the variance in global life expectancy.",
            "Spending disparities are statistically meaningful: ANOVA confirms that categorizing countries by health expenditure reveals highly significant differences in life expectancy.",
            "Actionable takeaway: While wealth (GDP) matters, building fundamental healthcare infrastructure (physicians, immunizations) acts as a compounding shield against mortality."
        ],
        font_size=18,
    )

    # ── Slide 11 – Future Scope ──
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "Future Scope", "Potential expansions of the project")
    add_bullets(
        slide, Inches(0.85), Inches(1.8), Inches(11.1), Inches(4.6),
        [
            "Longitudinal Trend Analysis: Moving beyond a single snapshot to perform time-series forecasting (ARIMA) on life expectancy trajectories over the next decade.",
            "Machine Learning Integration: Upgrading the OLS regression to Random Forests or Gradient Boosting for higher predictive accuracy and non-linear relationship modeling.",
            "Regional Groupings: Expanding ANOVA to test interactions between geographical continents and spending levels, rather than just global spending tiers.",
            "Automated Reporting: Extending the dashboard to generate downloadable PDF/Word summaries for individual countries."
        ],
        font_size=19,
    )

    prs.save(OUTPUT)
    print(f"Saved presentation to {OUTPUT}")


def main():
    metrics = load_metrics()
    build_presentation(metrics)


if __name__ == "__main__":
    main()

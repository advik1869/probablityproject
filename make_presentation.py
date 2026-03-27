from pathlib import Path

import pandas as pd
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
OUTPUT = ROOT / "Global_Health_Data_Analyzer_Presentation.pptx"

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
    status_means = latest.groupby("status")["life_expectancy"].mean().sort_values(ascending=False)

    corr = (
        df.select_dtypes("number")
        .corr(numeric_only=True)["life_expectancy"]
        .drop("life_expectancy")
        .sort_values(key=lambda s: s.abs(), ascending=False)
    )

    predictors = ["adult_mortality", "gdp", "schooling", "income_composition_of_resources"]
    model_df = df[["life_expectancy"] + predictors].dropna()
    X = sm.add_constant(model_df[predictors])
    y = model_df["life_expectancy"]
    model = sm.OLS(y, X).fit()
    predictions = model.predict(X)

    groups = [grp["life_expectancy"].dropna().values for _, grp in df.groupby("status")]
    anova_f, anova_p = stats.f_oneway(*groups)

    return {
        "df": df,
        "latest_year": latest_year,
        "latest": latest,
        "status_means": status_means,
        "corr": corr,
        "predictors": predictors,
        "model_df": model_df,
        "model": model,
        "predictions": predictions,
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


def build_presentation(metrics):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Slide 1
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
        slide,
        Inches(0.8),
        Inches(2.35),
        Inches(6.2),
        Inches(2.3),
        [
            "Interactive Streamlit dashboard built on the WHO life expectancy dataset",
            "Demonstrates EDA, correlation, multiple linear regression, and ANOVA",
            "Turns statistical results into an understandable decision-support app",
        ],
        font_size=18,
    )
    add_kpi_card(slide, Inches(7.8), Inches(2.5), Inches(2.0), Inches(1.4), "Countries", "193", "Unique countries analyzed")
    add_kpi_card(slide, Inches(9.95), Inches(2.5), Inches(2.0), Inches(1.4), "Rows", "2,938", "Usable observations")
    add_kpi_card(slide, Inches(7.8), Inches(4.1), Inches(2.0), Inches(1.4), "Years", "2000-2015", "Time range covered")
    add_kpi_card(slide, Inches(9.95), Inches(4.1), Inches(2.0), Inches(1.4), "Variables", "22", "Health and social indicators")
    add_footer(slide, "Prepared from the project in /HealthAnalyse")

    # Slide 2
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "Project Goal", "What problem the dashboard solves")
    add_bullets(
        slide,
        Inches(0.8),
        Inches(1.8),
        Inches(5.8),
        Inches(4.8),
        [
            "Understand how health, economic, and social variables relate to life expectancy.",
            "Present Probability and Statistics concepts through an interactive, user-friendly interface.",
            "Help users move from raw data to evidence-based interpretation without needing to code.",
        ],
        font_size=20,
    )
    add_bullets(
        slide,
        Inches(6.9),
        Inches(1.8),
        Inches(5.4),
        Inches(4.8),
        [
            "Landing page for context and dataset overview",
            "EDA page for distributions, outliers, and relationships",
            "Regression page for predictive modeling and scenario analysis",
            "ANOVA page for testing group differences statistically",
        ],
        font_size=18,
    )

    # Slide 3
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "Dataset Snapshot", "WHO Life Expectancy dataset used in the app")
    add_kpi_card(slide, Inches(0.8), Inches(1.8), Inches(2.5), Inches(1.5), "Average life expectancy", "69.2 years", "Overall mean across all rows")
    add_kpi_card(slide, Inches(3.55), Inches(1.8), Inches(2.5), Inches(1.5), "Highest in 2015", "Slovenia: 88.0", "Best observed value")
    add_kpi_card(slide, Inches(6.3), Inches(1.8), Inches(2.5), Inches(1.5), "Lowest in 2015", "Sierra Leone: 51.0", "Lowest observed value")
    gap_value = metrics["status_means"].iloc[0] - metrics["status_means"].iloc[-1]
    add_kpi_card(slide, Inches(9.05), Inches(1.8), Inches(2.5), Inches(1.5), "Status gap in 2015", f"{gap_value:.1f} years", "Developed vs developing")
    add_bullets(
        slide,
        Inches(0.9),
        Inches(3.7),
        Inches(5.6),
        Inches(2.4),
        [
            "The dataset combines demographic, vaccination, mortality, GDP, schooling, and disease indicators.",
            "It is broad enough to support descriptive analysis, prediction, and hypothesis testing in one project.",
        ],
        font_size=18,
    )
    add_column_chart(
        slide,
        Inches(6.65),
        Inches(3.2),
        Inches(5.5),
        Inches(3.0),
        f"Life expectancy by status ({metrics['latest_year']})",
        [str(x) for x in metrics["status_means"].index.tolist()],
        [float(x) for x in metrics["status_means"].values.tolist()],
    )

    # Slide 4
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "System Workflow", "How the application is structured")
    add_bullets(
        slide,
        Inches(0.8),
        Inches(1.7),
        Inches(11.6),
        Inches(4.8),
        [
            "Data acquisition and cleaning: raw WHO data is prepared into a consistent analysis-ready dataset.",
            "Landing page: introduces the dataset, key variables, and project navigation.",
            "EDA module: shows histograms, box plots, scatter plots, and a choropleth map.",
            "Correlation and regression module: quantifies relationships and builds an OLS prediction model.",
            "ANOVA module: tests whether categorical groups differ significantly in life expectancy or other metrics.",
        ],
        font_size=20,
    )

    # Slide 5
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "EDA Insights", "What the first analysis stage reveals")
    corr_top = metrics["corr"].head(6)
    add_column_chart(
        slide,
        Inches(0.75),
        Inches(1.85),
        Inches(6.3),
        Inches(3.8),
        "Top correlations with life expectancy",
        [name.replace("_", " ").title() for name in corr_top.index.tolist()],
        [float(v) for v in corr_top.values.tolist()],
    )
    add_bullets(
        slide,
        Inches(7.3),
        Inches(1.9),
        Inches(5.2),
        Inches(4.9),
        [
            f"Schooling has the strongest positive correlation with life expectancy ({metrics['corr']['schooling']:.3f}).",
            f"Adult mortality has the strongest negative correlation ({metrics['corr']['adult_mortality']:.3f}).",
            f"Income composition of resources and BMI also show meaningful positive relationships.",
            "EDA helps identify which variables are worth carrying into regression and hypothesis testing.",
        ],
        font_size=18,
    )

    # Slide 6
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "Regression Model", "Multiple Linear Regression for life expectancy prediction")
    add_kpi_card(slide, Inches(0.8), Inches(1.7), Inches(2.3), Inches(1.3), "Rows used", f"{len(metrics['model_df']):,}", "Model training rows")
    add_kpi_card(slide, Inches(3.3), Inches(1.7), Inches(2.1), Inches(1.3), "R-squared", f"{metrics['model'].rsquared:.3f}", "Explained variation")
    add_kpi_card(slide, Inches(5.6), Inches(1.7), Inches(2.1), Inches(1.3), "Adj. R-squared", f"{metrics['model'].rsquared_adj:.3f}", "Adjusted for predictors")
    add_kpi_card(slide, Inches(7.9), Inches(1.7), Inches(2.6), Inches(1.3), "Model p-value", f"{metrics['model'].f_pvalue:.2e}", "Overall significance")
    add_bullets(
        slide,
        Inches(0.85),
        Inches(3.35),
        Inches(11.0),
        Inches(2.8),
        [
            "Predictors used: adult mortality, GDP, schooling, and income composition of resources.",
            f"A one-unit increase in schooling raises predicted life expectancy by about {metrics['model'].params['schooling']:.2f} years, holding other predictors constant.",
            f"A one-unit increase in adult mortality lowers predicted life expectancy by about {abs(metrics['model'].params['adult_mortality']):.3f} years.",
            "All selected predictors are statistically significant in this model.",
        ],
        font_size=17,
    )

    # Slide 7
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "ANOVA Findings", "Testing whether group differences are statistically meaningful")
    add_column_chart(
        slide,
        Inches(0.8),
        Inches(1.9),
        Inches(5.8),
        Inches(3.2),
        "Status comparison",
        [str(x) for x in metrics["status_means"].index.tolist()],
        [float(x) for x in metrics["status_means"].values.tolist()],
    )
    add_kpi_card(slide, Inches(7.0), Inches(1.95), Inches(2.2), Inches(1.4), "F-statistic", f"{metrics['anova_f']:.2f}", "One-way ANOVA on status")
    add_kpi_card(slide, Inches(9.4), Inches(1.95), Inches(2.4), Inches(1.4), "P-value", f"{metrics['anova_p']:.2e}", "Strong statistical significance")
    add_bullets(
        slide,
        Inches(6.9),
        Inches(3.8),
        Inches(5.1),
        Inches(2.4),
        [
            f"Developed countries average {metrics['status_means'].iloc[0]:.1f} years in 2015.",
            f"Developing countries average {metrics['status_means'].iloc[-1]:.1f} years in 2015.",
            "Because the p-value is far below 0.05, we reject the null hypothesis and conclude that status groups differ significantly.",
        ],
        font_size=18,
    )

    # Slide 8
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "Why This Project Matters", "Academic and practical value")
    add_bullets(
        slide,
        Inches(0.85),
        Inches(1.8),
        Inches(11.2),
        Inches(4.8),
        [
            "Shows end-to-end understanding of a statistics workflow: exploration, modeling, and inference.",
            "Demonstrates technical skills in Python, Streamlit, pandas, Plotly, SciPy, and statsmodels.",
            "Transforms theoretical Probability and Statistics concepts into an applied public-health use case.",
            "Makes statistical results explainable for non-technical users through visual design and guided interpretation.",
        ],
        font_size=20,
    )

    # Slide 9
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, "Conclusion and Future Scope")
    add_bullets(
        slide,
        Inches(0.85),
        Inches(1.8),
        Inches(11.1),
        Inches(4.6),
        [
            "The dashboard successfully combines descriptive statistics, predictive modeling, and hypothesis testing in one project.",
            "Key finding: education, adult mortality, and resource composition are strongly associated with life expectancy.",
            "Future improvements: add time-series forecasting, model comparison, downloadable reports, and richer country-level storytelling.",
            "Demo close: launch the Streamlit app and walk through the EDA, Regression, and ANOVA pages.",
        ],
        font_size=20,
    )

    prs.save(OUTPUT)


def main():
    metrics = load_metrics()
    build_presentation(metrics)
    print(OUTPUT)


if __name__ == "__main__":
    main()

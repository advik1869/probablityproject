import numpy as np
import plotly.express as px
import streamlit as st

from ui_helpers import (
    apply_shared_styles,
    correlation_strength,
    describe_distribution,
    hero,
    load_data,
    numeric_columns,
    pretty_label,
    render_summary_card,
    render_navbar,
)


st.set_page_config(page_title="EDA", page_icon="📊", layout="wide", initial_sidebar_state="collapsed")
apply_shared_styles()
render_navbar()

df = load_data()
num_cols = numeric_columns(df)
cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

hero(
    "Exploratory Data Analysis",
    "Use this page to understand the shape of the data before jumping into formal statistical tests. The goal is to spot spread, skew, outliers, and visible relationships.",
    kicker="Page 1 of 3",
)

st.markdown(
    """
    <div class="info-panel">
        <div class="section-label">What To Look For</div>
        Use one view at a time. Start with a distribution, then check a relationship, then compare countries on the map.
    </div>
    """,
    unsafe_allow_html=True,
)

tab_dist, tab_rel, tab_map = st.tabs(["Distribution", "Relationship", "Map"])

with tab_dist:
    st.markdown("### Distribution explorer")
    dist_var = st.selectbox(
        "Choose a numeric variable",
        num_cols,
        index=num_cols.index("life_expectancy") if "life_expectancy" in num_cols else 0,
    )
    series = df[dist_var].dropna()

    stat1, stat2, stat3, stat4 = st.columns(4)
    stat1.metric("Mean", f"{series.mean():.2f}")
    stat2.metric("Median", f"{series.median():.2f}")
    stat3.metric("Std. dev.", f"{series.std():.2f}")
    stat4.metric("Skew", f"{series.skew():.2f}")

    fig_hist = px.histogram(
        df,
        x=dist_var,
        marginal="box",
        nbins=35,
        title=f"Distribution of {pretty_label(dist_var)}",
        color_discrete_sequence=["#2563eb"],
    )
    fig_hist.update_layout(
        height=460,
        annotations=[
            dict(
                text="Box Plot",
                x=0.01, y=1.12,
                xref="paper", yref="paper",
                showarrow=False,
                font=dict(size=14, color="#475569"),
            ),
            dict(
                text="Histogram",
                x=0.01, y=0.52,
                xref="paper", yref="paper",
                showarrow=False,
                font=dict(size=14, color="#475569"),
            ),
        ],
    )
    st.plotly_chart(fig_hist, use_container_width=True)
    st.info(describe_distribution(series))
    q1, q3 = series.quantile([0.25, 0.75])
    render_summary_card(
        "Summary",
        [
            f"This view combines a box plot and a histogram for {pretty_label(dist_var)}.",
            f"Most values lie roughly between {q1:.1f} and {q3:.1f}, with a median near {series.median():.1f}.",
            f"The average is {series.mean():.1f}, and the pattern looks {'right-skewed' if series.skew() > 0.5 else 'left-skewed' if series.skew() < -0.5 else 'fairly balanced'}.",
        ],
    )
    st.markdown(
        """
        <div class="info-panel">
            <div class="section-label">How To Read This Distribution</div>
            The bars show how often values appear. The line inside the box plot marks the median.
            If the graph is heavily skewed, the median is often more reliable than the mean.
            Points far from the main cluster may indicate outliers.
        </div>
        """,
        unsafe_allow_html=True,
    )

with tab_rel:
    st.markdown("### Relationship explorer")
    default_x = num_cols.index("adult_mortality") if "adult_mortality" in num_cols else 0
    default_y = num_cols.index("life_expectancy") if "life_expectancy" in num_cols else min(1, len(num_cols) - 1)
    scat_x = st.selectbox("X-axis", num_cols, index=default_x)
    scat_y = st.selectbox("Y-axis", num_cols, index=default_y)
    color_by = st.selectbox("Color points by", ["None"] + cat_cols)

    if color_by == "None":
        fig_scatter = px.scatter(
            df, x=scat_x, y=scat_y, opacity=0.68, trendline="ols",
            title=f"{pretty_label(scat_y)} vs {pretty_label(scat_x)}",
            color_discrete_sequence=["#dc2626"],
        )
    else:
        fig_scatter = px.scatter(
            df, x=scat_x, y=scat_y, opacity=0.68, color=color_by, trendline="ols",
            title=f"{pretty_label(scat_y)} vs {pretty_label(scat_x)}",
        )

    fig_scatter.update_layout(height=520)
    st.plotly_chart(fig_scatter, use_container_width=True)

    paired = df[[scat_x, scat_y]].dropna()
    corr = paired[scat_x].corr(paired[scat_y]) if len(paired) > 1 else np.nan
    if not np.isnan(corr):
        direction = "positive" if corr >= 0 else "negative"
        trend_sentence = (
            f"as **{pretty_label(scat_x).lower()}** increases, **{pretty_label(scat_y).lower()}** also tends to increase"
            if corr >= 0
            else f"as **{pretty_label(scat_x).lower()}** increases, **{pretty_label(scat_y).lower()}** tends to decrease"
        )
        st.info(
            f"The relationship is {correlation_strength(corr)} and {direction} (Pearson r = {corr:.2f}). Use the Regression page if you want to predict one variable from another set of variables."
        )
        render_summary_card(
            "Summary",
            [
                f"This scatter plot compares {pretty_label(scat_x)} with {pretty_label(scat_y)}.",
                f"The relationship is {correlation_strength(corr)} and {direction}, with Pearson r = {corr:.2f}.",
                f"In simple terms, {trend_sentence.replace('**', '')}.",
            ],
        )
    st.markdown(
        """
        <div class="info-panel">
            <div class="section-label">How To Read This Relationship Plot</div>
            Each dot is one observation. If the dots rise from left to right, the relationship is positive.
            If they fall, the relationship is negative. A tighter cloud means a stronger relationship, while a wide scattered cloud means a weaker one.
        </div>
        """,
        unsafe_allow_html=True,
    )

with tab_map:
    st.markdown("### Global comparison")
    map_col1, map_col2 = st.columns([1, 1])
    with map_col1:
        year_options = sorted(df["year"].unique().tolist(), reverse=True)
        selected_year = st.selectbox("Choose a year for the map", year_options, index=0)
    with map_col2:
        map_cols = [col for col in num_cols if col != "year"]
        map_metric = st.selectbox(
            "Choose a metric to color countries",
            map_cols,
            index=map_cols.index("life_expectancy") if "life_expectancy" in map_cols else 0,
        )

    df_map = df[df["year"] == selected_year]
    map_series = df_map[map_metric].dropna()
    top_country = df_map.nlargest(1, map_metric)[["country", map_metric]].iloc[0]
    bottom_country = df_map.nsmallest(1, map_metric)[["country", map_metric]].iloc[0]
    fig_map = px.choropleth(
        df_map,
        locations="country_code",
        color=map_metric,
        hover_name="country",
        color_continuous_scale="Blues",
        title=f"{pretty_label(map_metric)} by country in {selected_year}",
    )
    fig_map.update_layout(height=520)
    st.plotly_chart(fig_map, use_container_width=True)
    render_summary_card(
        "Summary",
        [
            f"This map shows {pretty_label(map_metric).lower()} across countries in {selected_year}.",
            f"The average value in this view is {map_series.mean():.1f}.",
            f"{top_country['country']} is highest at {float(top_country[map_metric]):.1f}, while {bottom_country['country']} is lowest at {float(bottom_country[map_metric]):.1f}.",
        ],
    )
    st.markdown(
        """
        <div class="info-panel">
            <div class="section-label">How To Read This Map</div>
            Each country is colored by the selected metric. Darker and lighter shades show higher or lower values depending on the scale.
            If whole regions look very different from others, those gaps may be worth testing later using regression or ANOVA.
        </div>
        """,
        unsafe_allow_html=True,
    )

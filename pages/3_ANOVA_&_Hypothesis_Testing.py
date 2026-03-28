import numpy as np
import pandas as pd
import plotly.express as px
import scipy.stats as stats
import statsmodels.api as sm
import streamlit as st
from statsmodels.formula.api import ols

from ui_helpers import (
    apply_shared_styles,
    categorical_columns,
    hero,
    load_data,
    numeric_columns,
    pretty_label,
    render_summary_card,
    render_navbar,
)


st.set_page_config(page_title="ANOVA & Hypothesis Testing", page_icon="🧪", layout="wide", initial_sidebar_state="collapsed")
apply_shared_styles()
render_navbar()

df = load_data().copy()
if "health_expenditure_gdp" in df.columns:
    df["spending_level"] = pd.qcut(df["health_expenditure_gdp"], q=3, labels=["Low", "Medium", "High"], duplicates="drop")

cat_cols = categorical_columns(df)
num_cols = numeric_columns(df, exclude=["year"])

hero(
    "ANOVA And Hypothesis Testing",
    "This page checks whether differences between groups are large enough to be statistically meaningful. ANOVA is useful when you want to compare averages across categories such as development status or income level.",
    kicker="Page 3 of 3",
)

st.markdown(
    """
    <div class="info-panel">
        <div class="section-label">Core Idea</div>
        ANOVA helps test whether differences between group averages are real. The null hypothesis assumes all group means are the same. If the p-value is small, we reject that assumption and conclude that at least one group differs significantly, not just because of random variation.
    </div>
    """,
    unsafe_allow_html=True,
)

with st.expander("What is a p-value and how is it calculated?"):
    st.markdown(
        """
        A **p-value** is the probability of getting a test statistic at least as extreme as the one we observed,
        **assuming the null hypothesis is true**.

        In this ANOVA section:
        - The null hypothesis says all group means are equal.
        - A small p-value, usually less than `0.05`, suggests the group differences are statistically significant.
        """
    )
    st.markdown("**ANOVA test statistic**")
    st.latex(r"F = \frac{MS_{between}}{MS_{within}}")
    st.latex(r"MS_{between} = \frac{SS_{between}}{k-1}, \quad MS_{within} = \frac{SS_{within}}{N-k}")
    st.markdown(
        """
        - **SS** means **Sum of Squares**. It measures how much variation is present.
        - **SS_between** measures variation **between the group means**.
        - **SS_within** measures variation **inside each group**.
        - **MS** means **Mean Square**, which is the sum of squares divided by its degrees of freedom.
        - In simple terms, ANOVA compares how different the groups are from each other versus how much natural variation already exists within the groups.
        """
    )
    st.markdown("**P-value from the F distribution**")
    st.latex(r"p\text{-value} = P(F_{df_1, df_2} \geq F_{observed})")
    st.caption(
        "Here, k is the number of groups, N is the total number of observations, df1 = k - 1, and df2 = N - k."
    )

tab1, tab2 = st.tabs(["One-Way ANOVA", "Two-Way ANOVA"])

with tab1:
    st.markdown("### Compare one categorical factor against one numeric metric")
    c1, c2 = st.columns(2)
    with c1:
        cat_var = st.selectbox(
            "Categorical factor",
            cat_cols,
            index=cat_cols.index("status") if "status" in cat_cols else 0,
        )
    with c2:
        num_var = st.selectbox(
            "Numeric metric",
            num_cols,
            index=num_cols.index("life_expectancy") if "life_expectancy" in num_cols else 0,
        )

    analysis_df = df[[cat_var, num_var]].dropna()
    summary_by_group = (
        analysis_df.groupby(cat_var)[num_var]
        .agg(["count", "mean", "median", "std"])
        .round(2)
        .reset_index()
    )
    highest_group = summary_by_group.sort_values("median", ascending=False).iloc[0]
    lowest_group = summary_by_group.sort_values("median", ascending=True).iloc[0]
    median_gap = float(highest_group["median"] - lowest_group["median"])

    st.markdown(
        f"""
        <div class="info-panel">
            <div class="section-label">What This Plot Is Saying</div>
            This chart compares the distribution of <strong>{pretty_label(num_var).lower()}</strong> across
            <strong>{pretty_label(cat_var).lower()}</strong> groups.<br><br>
            The center line inside each box is the <strong>median</strong>. Taller boxes mean more variation.
            Points outside the whiskers are <strong>outliers</strong>.<br><br>
            In the current view, <strong>{highest_group[cat_var]}</strong> has the higher typical value.
            Its median is about <strong>{median_gap:.1f}</strong> units above <strong>{lowest_group[cat_var]}</strong>.
        </div>
        """,
        unsafe_allow_html=True,
    )

    fig_box = px.box(
        analysis_df,
        x=cat_var,
        y=num_var,
        color=cat_var,
        title=f"How {pretty_label(num_var)} differs across {pretty_label(cat_var)} groups",
        points="outliers",
    )
    fig_box.update_layout(
        height=480,
        showlegend=False,
        xaxis_title=pretty_label(cat_var),
        yaxis_title=pretty_label(num_var),
    )
    st.plotly_chart(fig_box, use_container_width=True)

    metric_cols = st.columns(min(4, len(summary_by_group)))
    for idx, row in summary_by_group.head(4).iterrows():
        metric_cols[idx].metric(
            f"{row[cat_var]} median",
            f"{row['median']:.1f}",
            f"mean {row['mean']:.1f}",
        )

    groups = [group[num_var].values for _, group in analysis_df.groupby(cat_var) if len(group) > 1]
    if len(groups) < 2:
        st.error("At least two groups with more than one observation are required.")
    else:
        f_stat, p_val = stats.f_oneway(*groups)
        r1, r2 = st.columns(2)
        r1.metric("F-statistic", f"{f_stat:.3f}")
        r2.metric("P-value", f"{p_val:.3e}")

        if p_val < 0.05:
            st.success(
                f"The p-value is below 0.05, so we reject the null hypothesis. Average {pretty_label(num_var).lower()} differs significantly across {pretty_label(cat_var).lower()} groups."
            )
        else:
            st.warning(
                f"The p-value is above 0.05, so we do not have strong evidence that average {pretty_label(num_var).lower()} differs across {pretty_label(cat_var).lower()} groups."
            )

        # ── Dynamic summary below One-Way ANOVA ──
        overall_mean = analysis_df[num_var].mean()
        n_groups = len(summary_by_group)
        conclusion = (
            f"The difference is statistically significant (p = {p_val:.3e}), meaning the groups are unlikely to have the same average."
            if p_val < 0.05
            else f"The difference is not statistically significant (p = {p_val:.3e}), so we cannot confirm the groups have different averages."
        )
        render_summary_card(
            "One-Way ANOVA Summary",
            [
                f"This box plot compares {pretty_label(num_var).lower()} across {n_groups} groups of {pretty_label(cat_var).lower()}.",
                f"Overall mean {pretty_label(num_var).lower()}: {overall_mean:.2f}.",
                f"Highest group: \"{highest_group[cat_var]}\" (median {highest_group['median']:.2f}, mean {highest_group['mean']:.2f}).",
                f"Lowest group: \"{lowest_group[cat_var]}\" (median {lowest_group['median']:.2f}, mean {lowest_group['mean']:.2f}).",
                f"F-statistic: {f_stat:.3f}. {conclusion}",
            ],
        )

    with st.expander("Open group summary table"):
        st.dataframe(summary_by_group, use_container_width=True)

with tab2:
    st.markdown("### Test two categorical factors at the same time")
    if len(cat_cols) < 2:
        st.warning("This dataset needs at least two categorical variables for a two-way ANOVA.")
    else:
        c1, c2, c3 = st.columns(3)
        with c1:
            factor1 = st.selectbox(
                "Factor 1",
                cat_cols,
                index=cat_cols.index("status") if "status" in cat_cols else 0,
                key="factor1",
            )
        factor2_options = [col for col in cat_cols if col != factor1]
        with c2:
            factor2 = st.selectbox(
                "Factor 2",
                factor2_options,
                index=factor2_options.index("spending_level") if "spending_level" in factor2_options else 0,
                key="factor2",
            )
        with c3:
            dep_var = st.selectbox(
                "Dependent variable",
                num_cols,
                index=num_cols.index("life_expectancy") if "life_expectancy" in num_cols else 0,
                key="dep_var",
            )

        interaction_df = df[[factor1, factor2, dep_var]].dropna()
        fig_interaction = px.box(
            interaction_df,
            x=factor1,
            y=dep_var,
            color=factor2,
            title=f"{pretty_label(dep_var)} by {pretty_label(factor1)} and {pretty_label(factor2)}",
        )
        fig_interaction.update_layout(height=500)
        st.plotly_chart(fig_interaction, use_container_width=True)

        safe_df = interaction_df.rename(
            columns={
                factor1: "factor_one",
                factor2: "factor_two",
                dep_var: "dependent_value",
            }
        )
        formula = "dependent_value ~ C(factor_one) + C(factor_two) + C(factor_one):C(factor_two)"
        model = ols(formula, data=safe_df).fit()
        anova_table = sm.stats.anova_lm(model, typ=2).reset_index().rename(columns={"index": "Effect"})

        anova_table["Significant (<0.05)"] = np.where(anova_table["PR(>F)"] < 0.05, "Yes", "No")

        significant_effects = anova_table[
            (anova_table["Effect"] != "Residual") & (anova_table["PR(>F)"] < 0.05)
        ]["Effect"].tolist()

        if significant_effects:
            readable_effects = [
                effect.replace("C(factor_one)", pretty_label(factor1))
                .replace("C(factor_two)", pretty_label(factor2))
                .replace(":", " x ")
                for effect in significant_effects
            ]
            st.success(
                "Statistically significant effects were detected for: "
                + ", ".join(readable_effects)
                + "."
            )
        else:
            st.warning("No statistically significant main or interaction effects were detected at the 0.05 level.")

        # ── Dynamic summary below graph ──
        group_means_f1 = interaction_df.groupby(factor1)[dep_var].mean()
        group_means_f2 = interaction_df.groupby(factor2)[dep_var].mean()
        overall_mean = interaction_df[dep_var].mean()

        best_f1 = group_means_f1.idxmax()
        best_f1_val = group_means_f1.max()
        worst_f1 = group_means_f1.idxmin()
        worst_f1_val = group_means_f1.min()

        best_f2 = group_means_f2.idxmax()
        best_f2_val = group_means_f2.max()

        # Check interaction significance
        interaction_key = "C(factor_one):C(factor_two)"
        interaction_row = anova_table[anova_table["Effect"] == interaction_key]
        if not interaction_row.empty and float(interaction_row["PR(>F)"].iloc[0]) < 0.05:
            interaction_note = f"The interaction between {pretty_label(factor1)} and {pretty_label(factor2)} is statistically significant, meaning the effect of one factor depends on the level of the other."
        else:
            interaction_note = f"The interaction between {pretty_label(factor1)} and {pretty_label(factor2)} is not statistically significant, suggesting each factor acts independently on {pretty_label(dep_var).lower()}."

        summary_bullets = [
            f"This box plot compares {pretty_label(dep_var).lower()} across groups of {pretty_label(factor1).lower()} (x-axis), colored by {pretty_label(factor2).lower()}.",
            f"Overall mean {pretty_label(dep_var).lower()}: {overall_mean:.2f}.",
            f"Among {pretty_label(factor1).lower()} groups, \"{best_f1}\" has the highest average ({best_f1_val:.2f}) and \"{worst_f1}\" has the lowest ({worst_f1_val:.2f}).",
            f"Among {pretty_label(factor2).lower()} groups, \"{best_f2}\" has the highest average ({best_f2_val:.2f}).",
            interaction_note,
        ]
        render_summary_card("Two-Way ANOVA Summary", summary_bullets)

        with st.expander("Open full two-way ANOVA table"):
            st.dataframe(anova_table.round(4), use_container_width=True)

st.markdown("### Before trusting ANOVA results")
st.markdown(
    """
    - Group sizes should not be extremely unbalanced.
    - The dependent variable should be roughly continuous within each group.
    - ANOVA tests differences in means, not which specific groups differ. Post-hoc tests would be the next step if you need that detail.
    """
)

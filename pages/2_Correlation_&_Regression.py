import numpy as np
import pandas as pd
import plotly.express as px
import statsmodels.api as sm
import streamlit as st

from ui_helpers import (
    apply_shared_styles,
    correlation_strength,
    hero,
    load_data,
    numeric_columns,
    pretty_label,
    render_equation_card,
    render_navbar,
)


st.set_page_config(page_title="Correlation & Regression", page_icon="📈", layout="wide", initial_sidebar_state="collapsed")
apply_shared_styles()
render_navbar()

df = load_data()
numeric_cols = numeric_columns(df)
numeric_df = df[numeric_cols]


def metric_bounds(series: pd.Series) -> tuple[float, float, float]:
    clean = series.dropna()
    lower = float(clean.quantile(0.05))
    upper = float(clean.quantile(0.95))
    step = float((upper - lower) / 100) if upper > lower else 1.0
    return lower, upper, max(step, 0.01)

hero(
    "Correlation And Regression",
    "This page moves from visual patterns to measurable relationships. First, check which variables move together. Then, build a regression model to estimate a target variable from several predictors.",
    kicker="Page 2 of 3",
)

st.markdown(
    """
    <div class="info-panel">
        <div class="section-label">Plain-Language Difference</div>
        <strong>Correlation</strong> tells you whether variables move together.<br>
        <strong>Regression</strong> estimates how much the target changes when predictors change, while holding the other predictors constant.
    </div>
    """,
    unsafe_allow_html=True,
)

tab1, tab2 = st.tabs(["Correlation Matrix", "Multiple Linear Regression"])

with tab1:
    st.markdown("### Correlation analysis")
    method_label = st.radio("Choose a method", ["Pearson", "Spearman"], horizontal=True)
    method = "pearson" if method_label == "Pearson" else "spearman"

    default_vars = [
        col
        for col in [
            "life_expectancy",
            "adult_mortality",
            "health_expenditure_gdp",
            "physicians_density",
            "infant_deaths",
            "alcohol",
        ]
        if col in numeric_cols
    ]
    vars_to_corr = st.multiselect(
        "Select at least two variables",
        numeric_cols,
        default=default_vars,
    )

    if len(vars_to_corr) > 1:
        corr_matrix = numeric_df[vars_to_corr].corr(method=method)
        fig_corr = px.imshow(
            corr_matrix,
            text_auto=".2f",
            aspect="auto",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            title=f"{method_label} correlation matrix",
        )
        fig_corr.update_layout(height=560)
        st.plotly_chart(fig_corr, use_container_width=True)

        pairs = (
            corr_matrix.where(~np.eye(len(corr_matrix), dtype=bool))
            .stack()
            .reset_index()
            .rename(columns={"level_0": "var_1", "level_1": "var_2", 0: "correlation"})
        )
        pairs["pair_key"] = pairs.apply(lambda row: tuple(sorted([row["var_1"], row["var_2"]])), axis=1)
        strongest = pairs.loc[pairs.groupby("pair_key")["correlation"].apply(lambda s: s.abs().idxmax())]
        strongest = strongest.sort_values("correlation", key=lambda s: s.abs(), ascending=False).head(3)

        st.markdown("### Strongest relationships in this selection")
        for _, row in strongest.iterrows():
            direction = "positive" if row["correlation"] >= 0 else "negative"
            st.markdown(
                f"- **{pretty_label(row['var_1'])}** and **{pretty_label(row['var_2'])}** show a {correlation_strength(row['correlation'])} {direction} relationship ({method_label} = {row['correlation']:.2f})."
            )

        if method == "pearson":
            st.caption("Pearson is best for linear relationships and is more sensitive to outliers.")
        else:
            st.caption("Spearman works on ranked values, so it is more robust when the relationship is monotonic but not perfectly linear.")
    else:
        st.warning("Select at least two variables to generate a correlation matrix.")

with tab2:
    st.markdown("### Regression model builder")
    st.markdown(
        """
        <div class="info-panel">
            <div class="section-label">What This Section Does</div>
            Multiple linear regression predicts one variable using several other variables at the same time.
            In this project, it helps estimate <strong>life expectancy</strong> using factors such as
            <strong>adult mortality</strong>, <strong>health expenditure</strong>, <strong>physicians density</strong>, and other health indicators.<br><br>
            It is useful because it shows how each factor relates to the target while keeping the other selected factors fixed.
        </div>
        """,
        unsafe_allow_html=True,
    )
    target_var = st.selectbox(
        "Target variable (Y)",
        numeric_cols,
        index=numeric_cols.index("life_expectancy") if "life_expectancy" in numeric_cols else 0,
    )

    default_predictors = [
        col
        for col in ["adult_mortality", "health_expenditure_gdp", "physicians_density", "bmi_overweight", "measles_immunization"]
        if col in numeric_cols and col != target_var
    ]
    predictor_vars = st.multiselect("Predictor variables (X)", numeric_cols, default=default_predictors)
    predictor_vars = [col for col in predictor_vars if col != target_var]

    st.caption(
        "Tip: keep the model focused. A small set of meaningful predictors is easier to explain than a very large model."
    )

    if not predictor_vars:
        st.info("Select at least one predictor variable to build the model.")
    else:
        model_df = numeric_df[[target_var] + predictor_vars].dropna()
        X = sm.add_constant(model_df[predictor_vars])
        y = model_df[target_var]
        model = sm.OLS(y, X).fit()

        st.markdown("### Model summary")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Rows used", f"{len(model_df):,}")
        m2.metric("R-squared", f"{model.rsquared:.3f}")
        m3.metric("Adj. R-squared", f"{model.rsquared_adj:.3f}")
        m4.metric("Model p-value", f"{model.f_pvalue:.2e}")
        st.markdown(
            f"""
            <div class="info-panel">
                <div class="section-label">What These Metrics Mean</div>
                <strong>Rows used:</strong> how many data records were actually included after missing values were removed. This matters because your conclusions are stronger when they come from more usable data.<br><br>
                <strong>R-squared:</strong> how much of the variation in life expectancy your model explains. <strong>{model.rsquared:.3f}</strong> means about <strong>{model.rsquared * 100:.1f}%</strong> of the variation is explained, which is fairly strong for a real-world health dataset.<br><br>
                <strong>Adj. R-squared:</strong> a corrected version of R-squared that accounts for how many predictors you used. This is important because it helps show whether the model is genuinely strong, not just inflated by adding extra variables.<br><br>
                <strong>Model p-value:</strong> tells you whether the model as a whole is statistically significant. <strong>{model.f_pvalue:.2e}</strong> means the model is extremely significant, so the relationships you found are very unlikely to be due to random chance.
            </div>
            """,
            unsafe_allow_html=True,
        )

        results_df = pd.DataFrame(
            {
                "Coefficient": model.params,
                "Std. Error": model.bse,
                "t-value": model.tvalues,
                "P-value": model.pvalues,
            }
        )
        results_df["Significant (<0.05)"] = np.where(results_df["P-value"] < 0.05, "Yes", "No")

        significant_predictors = results_df.drop(index="const", errors="ignore")
        significant_predictors = significant_predictors[significant_predictors["P-value"] < 0.05]
        if significant_predictors.empty:
            st.warning("None of the selected predictors are statistically significant at the 0.05 level in this model.")
        else:
            strongest_predictor = significant_predictors["Coefficient"].abs().idxmax()
            coef = model.params[strongest_predictor]
            direction = "increases" if coef > 0 else "decreases"
            st.success(
                f"The model suggests that **{pretty_label(strongest_predictor)}** has the largest statistically significant association with **{pretty_label(target_var)}**. Holding the other predictors constant, a one-unit increase in this variable {direction} the target by about {abs(coef):.3f} units."
            )

        st.markdown("### Regression equation")
        render_equation_card(target_var, float(model.params["const"]), predictor_vars, model.params)

        with st.expander("Open coefficient table and model diagnostics"):
            st.dataframe(results_df.round(4), use_container_width=True)
            predictions = model.predict(X)
            compare_df = pd.DataFrame({"Actual": y, "Predicted": predictions})
            fig_fit = px.scatter(
                compare_df,
                x="Actual",
                y="Predicted",
                trendline="ols",
                title="Actual vs predicted values",
                color_discrete_sequence=["#2563eb"],
            )
            fig_fit.update_layout(height=460)
            st.plotly_chart(fig_fit, use_container_width=True)

        if target_var == "life_expectancy":
            st.markdown("### Make the model useful")
            st.markdown(
                """
                Instead of treating regression as only a formula, use it here as a decision tool:
                choose a country, inspect its predicted life expectancy, and test how changes in important factors could shift the prediction.
                """
            )

            latest_year = int(df["year"].max())
            latest_df = df[df["year"] == latest_year].copy()
            available_countries = latest_df.dropna(subset=predictor_vars + [target_var])["country"].sort_values().unique().tolist()

            if available_countries:
                selected_country = st.selectbox(
                    f"Choose a country from {latest_year}",
                    available_countries,
                    index=available_countries.index("India") if "India" in available_countries else 0,
                )
                country_row = latest_df[latest_df["country"] == selected_country].iloc[0]

                current_inputs = pd.DataFrame([{var: float(country_row[var]) for var in predictor_vars}])
                current_prediction = float(model.predict(sm.add_constant(current_inputs, has_constant="add"))[0])
                actual_value = float(country_row[target_var])

                c1, c2, c3 = st.columns(3)
                c1.metric("Actual life expectancy", f"{actual_value:.1f} years")
                c2.metric("Model prediction", f"{current_prediction:.1f} years")
                c3.metric("Prediction gap", f"{actual_value - current_prediction:+.1f} years")

                st.markdown("#### Scenario simulator")
                st.caption("Adjust the selected predictors to estimate how the predicted life expectancy changes.")

                simulated_values: dict[str, float] = {}
                input_cols = st.columns(2)
                for idx, var in enumerate(predictor_vars):
                    lower, upper, step = metric_bounds(df[var])
                    current_value = float(country_row[var])
                    min_value = min(lower, current_value)
                    max_value = max(upper, current_value)
                    with input_cols[idx % 2]:
                        simulated_values[var] = st.slider(
                            pretty_label(var),
                            min_value=float(min_value),
                            max_value=float(max_value),
                            value=float(current_value),
                            step=float(step),
                            key=f"sim_{selected_country}_{var}",
                        )

                scenario_df = pd.DataFrame([simulated_values])
                scenario_prediction = float(model.predict(sm.add_constant(scenario_df, has_constant="add"))[0])
                predicted_change = scenario_prediction - current_prediction
                st.success(
                    f"If these inputs changed as selected, the model predicts life expectancy for {selected_country} would change by {predicted_change:+.2f} years to about {scenario_prediction:.2f} years."
                )

                contribution_rows = []
                for var in predictor_vars:
                    delta = simulated_values[var] - float(country_row[var])
                    impact = delta * float(model.params[var])
                    contribution_rows.append(
                        {
                            "Variable": pretty_label(var),
                            "Current": round(float(country_row[var]), 3),
                            "Scenario": round(float(simulated_values[var]), 3),
                            "Estimated impact on life expectancy": round(float(impact), 3),
                        }
                    )
                contribution_df = pd.DataFrame(contribution_rows).sort_values(
                    "Estimated impact on life expectancy", key=lambda s: s.abs(), ascending=False
                )
                st.dataframe(contribution_df, use_container_width=True)

                st.markdown("#### Which countries outperform or underperform the model?")
                score_df = latest_df.dropna(subset=predictor_vars + [target_var, "country"]).copy()
                preds = model.predict(sm.add_constant(score_df[predictor_vars], has_constant="add"))
                score_df["predicted_life_expectancy"] = preds
                score_df["residual"] = score_df[target_var] - score_df["predicted_life_expectancy"]
                top_over = score_df.nlargest(5, "residual")[["country", target_var, "predicted_life_expectancy", "residual"]]
                top_under = score_df.nsmallest(5, "residual")[["country", target_var, "predicted_life_expectancy", "residual"]]

                o1, o2 = st.columns(2)
                with o1:
                    st.markdown("Countries doing better than the model expects")
                    st.dataframe(top_over.round(2), use_container_width=True)
                with o2:
                    st.markdown("Countries doing worse than the model expects")
                    st.dataframe(top_under.round(2), use_container_width=True)

        st.markdown("### How to interpret this model")
        st.markdown(
            """
            - Higher R-squared means the model explains more of the target's variation.
            - Significant predictors have small p-values and are more likely to reflect a real relationship in the sample.
            - Regression shows association, not proof of causation.
            """
        )

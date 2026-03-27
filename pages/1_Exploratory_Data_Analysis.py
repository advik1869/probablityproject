import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="EDA", page_icon="📊", layout="wide")
st.title("📊 Exploratory Data Analysis (EDA)")

@st.cache_data
def load_data():
    return pd.read_csv("Cleaned_Life_Expectancy.csv")

df = load_data()

st.markdown("### Data Visualization\nExplore the distributions and relationships between different health and economic factors.")

col1, col2 = st.columns([1, 2])

with col1:
    st.markdown("#### Variable Distribution")
    numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns
    dist_var = st.selectbox("Select Variable to visualize distribution:", numeric_cols)
    fig_hist = px.histogram(df, x=dist_var, marginal="box",
                             title=f"Distribution of {dist_var.replace('_', ' ').title()}",
                             color_discrete_sequence=['#3b82f6'])
    st.plotly_chart(fig_hist, use_container_width=True)

with col2:
    st.markdown("#### Bivariate Relationship (Scatter Plot)")
    scat_x = st.selectbox("Select X-axis:", numeric_cols, index=list(numeric_cols).index("adult_mortality") if "adult_mortality" in numeric_cols else 0)
    scat_y = st.selectbox("Select Y-axis:", numeric_cols, index=list(numeric_cols).index("life_expectancy") if "life_expectancy" in numeric_cols else 1)
    fig_scatter = px.scatter(df, x=scat_x, y=scat_y, opacity=0.6,
                             title=f"{scat_y.replace('_', ' ').title()} vs {scat_x.replace('_', ' ').title()}",
                             color_discrete_sequence=['#ef4444'])
    st.plotly_chart(fig_scatter, use_container_width=True)

st.markdown("---")
st.markdown("#### Global Map Visualization")
if "country" in df.columns and "life_expectancy" in df.columns:
    latest_year = df['year'].max()
    df_latest = df[df['year'] == latest_year]
    fig_map = px.choropleth(df_latest, locations="country_code", color="life_expectancy",
                            hover_name="country", color_continuous_scale=px.colors.sequential.Viridis,
                            title=f"Global Life Expectancy ({latest_year})")
    st.plotly_chart(fig_map, use_container_width=True)

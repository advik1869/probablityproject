import numpy as np
import pandas as pd
import streamlit as st
from html import escape


ACCENT = "#1d4ed8"
ACCENT_SOFT = "#dbeafe"
INK = "#0f172a"
MUTED = "#475569"
SURFACE = "#f8fafc"


@st.cache_data
def load_data() -> pd.DataFrame:
    return pd.read_csv("Cleaned_Life_Expectancy.csv")


def apply_shared_styles() -> None:
    st.markdown(
        f"""
        <style>
            :root {{
                --accent: {ACCENT};
                --accent-soft: {ACCENT_SOFT};
                --ink: {INK};
                --muted: {MUTED};
                --surface: {SURFACE};
                --line: rgba(148, 163, 184, 0.22);
            }}
            .stApp {{
                background:
                    radial-gradient(circle at top right, rgba(59, 130, 246, 0.16), transparent 24%),
                    radial-gradient(circle at top left, rgba(14, 165, 233, 0.12), transparent 22%),
                    linear-gradient(180deg, #f8fbff 0%, #f3f7fc 52%, #eef4fb 100%);
            }}
            /* Hide default header */
            header[data-testid="stHeader"] {{
                display: none !important;
            }}
            .block-container {{
                padding-top: 1.5rem;
                padding-bottom: 2.5rem;
                max-width: 1180px;
            }}
            h1, h2, h3 {{
                color: {INK};
                letter-spacing: -0.02em;
            }}
            h3 {{
                font-size: 1.2rem;
                margin-bottom: 0.4rem;
            }}
            .hero-panel {{
                position: relative;
                overflow: hidden;
                padding: 2.3rem 2.15rem;
                border-radius: 30px;
                background:
                    radial-gradient(circle at 80% 20%, rgba(191, 219, 254, 0.24), transparent 22%),
                    radial-gradient(circle at 100% 0%, rgba(125, 211, 252, 0.18), transparent 28%),
                    linear-gradient(135deg, rgba(15, 23, 42, 0.98), rgba(30, 41, 59, 0.94) 42%, rgba(29, 78, 216, 0.90) 100%);
                color: white;
                margin-bottom: 1.2rem;
                border: 1px solid rgba(191, 219, 254, 0.16);
                box-shadow: 0 28px 80px rgba(15, 23, 42, 0.18);
            }}
            .hero-panel::after {{
                content: "";
                position: absolute;
                inset: auto -8% -22% auto;
                width: 320px;
                height: 320px;
                border-radius: 50%;
                background: radial-gradient(circle, rgba(255, 255, 255, 0.16), transparent 66%);
                pointer-events: none;
            }}
            .hero-panel h1, .hero-panel h2, .hero-panel h3, .hero-panel p {{
                color: white;
                margin: 0;
            }}
            .hero-kicker {{
                font-size: 0.8rem;
                letter-spacing: 0.12em;
                text-transform: uppercase;
                opacity: 0.82;
                margin-bottom: 0.6rem;
            }}
            .hero-copy {{
                max-width: 700px;
                font-size: 1.02rem;
                line-height: 1.65;
                opacity: 0.92;
                margin-top: 0.8rem;
            }}
            .info-panel {{
                padding: 1rem 1.1rem;
                border-radius: 18px;
                background: rgba(255, 255, 255, 0.84);
                border: 1px solid rgba(148, 163, 184, 0.18);
                margin-bottom: 1rem;
                box-shadow: 0 12px 38px rgba(15, 23, 42, 0.045);
                line-height: 1.65;
            }}
            .metric-tile {{
                background: linear-gradient(180deg, rgba(255, 255, 255, 0.97), rgba(248, 250, 252, 0.92));
                border: 1px solid rgba(148, 163, 184, 0.14);
                border-radius: 22px;
                padding: 1.1rem 1.15rem;
                box-shadow: 0 18px 44px rgba(15, 23, 42, 0.05);
                min-height: 122px;
            }}
            .metric-label {{
                color: {MUTED};
                font-size: 0.88rem;
                margin-bottom: 0.55rem;
            }}
            .metric-value {{
                color: {INK};
                font-size: 1.9rem;
                font-weight: 700;
                line-height: 1.1;
            }}
            .metric-note {{
                color: {MUTED};
                font-size: 0.86rem;
                margin-top: 0.5rem;
            }}
            .section-label {{
                color: {MUTED};
                text-transform: uppercase;
                letter-spacing: 0.08em;
                font-size: 0.78rem;
                margin-bottom: 0.25rem;
            }}
            .insight-chip {{
                display: inline-block;
                margin: 0.25rem 0.45rem 0.25rem 0;
                padding: 0.48rem 0.82rem;
                border-radius: 999px;
                background: linear-gradient(180deg, rgba(219, 234, 254, 0.95), rgba(219, 234, 254, 0.72));
                color: {ACCENT};
                font-size: 0.88rem;
                font-weight: 600;
            }}
            .landing-grid {{
                display: grid;
                grid-template-columns: minmax(0, 1.2fr) minmax(280px, 0.8fr);
                gap: 1rem;
                margin: 1rem 0 1.3rem;
            }}
            .landing-panel {{
                background: rgba(255, 255, 255, 0.72);
                border: 1px solid var(--line);
                border-radius: 24px;
                padding: 1.2rem 1.2rem 1.05rem;
                box-shadow: 0 18px 46px rgba(15, 23, 42, 0.05);
                backdrop-filter: blur(12px);
                height: 100%;
                margin-bottom: 0.55rem;
            }}
            .landing-panel h3 {{
                margin-top: 0;
            }}
            .eyebrow {{
                color: var(--muted);
                text-transform: uppercase;
                letter-spacing: 0.1em;
                font-size: 0.72rem;
                margin-bottom: 0.35rem;
            }}
            .lead-copy {{
                color: var(--muted);
                font-size: 0.96rem;
                line-height: 1.6;
                margin-bottom: 0.95rem;
            }}
            .guide-copy {{
                margin-top: 1rem;
                padding: 1rem 1.05rem;
                border-radius: 18px;
                background: linear-gradient(180deg, rgba(239, 246, 255, 0.98), rgba(219, 234, 254, 0.78));
                border: 1px solid rgba(96, 165, 250, 0.18);
                color: var(--accent);
                font-size: 1rem;
                line-height: 1.65;
                font-weight: 500;
            }}
            .field-label {{
                color: var(--muted);
                text-transform: uppercase;
                letter-spacing: 0.08em;
                font-size: 0.74rem;
                margin: 0.2rem 0 0.35rem;
            }}
            .stSelectbox label {{
                color: {MUTED} !important;
                font-size: 0.88rem !important;
                font-weight: 600 !important;
            }}
            .stSelectbox [data-baseweb="select"] > div {{
                min-height: 58px;
                border-radius: 18px;
                background: rgba(255, 255, 255, 0.92);
                border: 1px solid rgba(148, 163, 184, 0.24);
                box-shadow: 0 14px 34px rgba(15, 23, 42, 0.05);
            }}
            .stSelectbox {{
                margin-bottom: 0.65rem;
            }}
            .stSelectbox [data-baseweb="select"] span {{
                color: {INK};
                font-weight: 600;
            }}
            .stMultiSelect label {{
                color: {MUTED} !important;
                font-size: 0.88rem !important;
                font-weight: 600 !important;
            }}
            .stMultiSelect [data-baseweb="select"] > div {{
                min-height: 62px;
                border-radius: 18px;
                background: rgba(255, 255, 255, 0.96);
                border: 1.5px solid rgba(59, 130, 246, 0.28);
                box-shadow: 0 16px 36px rgba(15, 23, 42, 0.06);
            }}
            .stMultiSelect [data-baseweb="tag"] {{
                background: linear-gradient(135deg, #2563eb, #1d4ed8) !important;
                border-radius: 12px !important;
                border: none !important;
                color: white !important;
                box-shadow: 0 8px 20px rgba(37, 99, 235, 0.22);
            }}
            .stMultiSelect [data-baseweb="tag"] span {{
                color: white !important;
                font-weight: 600;
            }}
            .stMultiSelect [data-baseweb="select"] svg {{
                color: {INK};
                fill: {INK};
                opacity: 1;
            }}
            .page-path {{
                display: grid;
                gap: 0.65rem;
                margin-top: 0.95rem;
            }}
            .page-step {{
                display: grid;
                grid-template-columns: 36px minmax(0, 1fr);
                gap: 0.8rem;
                align-items: start;
            }}
            .page-step-index {{
                width: 36px;
                height: 36px;
                border-radius: 999px;
                display: inline-flex;
                align-items: center;
                justify-content: center;
                background: rgba(29, 78, 216, 0.10);
                color: var(--accent);
                font-weight: 700;
            }}
            .page-step strong {{
                display: block;
                color: var(--ink);
                margin-bottom: 0.12rem;
            }}
            .page-step span {{
                color: var(--muted);
                line-height: 1.5;
                font-size: 0.93rem;
            }}
            .section-shell {{
                margin: 1.5rem 0 1.25rem;
                padding: 1.25rem 1.2rem 1.3rem;
                border-radius: 26px;
                background: rgba(255, 255, 255, 0.68);
                border: 1px solid rgba(148, 163, 184, 0.14);
                box-shadow: 0 20px 54px rgba(15, 23, 42, 0.05);
                backdrop-filter: blur(14px);
            }}
            .section-heading {{
                display: flex;
                align-items: end;
                justify-content: space-between;
                gap: 1rem;
                margin-bottom: 0.85rem;
            }}
            .section-heading p {{
                color: var(--muted);
                margin: 0.3rem 0 0;
                line-height: 1.55;
                max-width: 640px;
            }}
            .flow-note {{
                padding: 1rem 1.05rem;
                border-radius: 18px;
                background: linear-gradient(180deg, rgba(255, 255, 255, 0.98), rgba(248, 250, 252, 0.92));
                border: 1px solid rgba(148, 163, 184, 0.16);
                margin-bottom: 0.9rem;
            }}
            .flow-note strong {{
                display: block;
                color: var(--ink);
                margin-bottom: 0.3rem;
            }}
            .flow-note span {{
                color: var(--muted);
                line-height: 1.6;
                font-size: 0.94rem;
            }}
            .equation-card {{
                background: linear-gradient(180deg, rgba(255,255,255,0.98), rgba(248,250,252,0.96));
                border: 1px solid rgba(148, 163, 184, 0.22);
                border-radius: 22px;
                padding: 1.2rem 1.3rem;
                box-shadow: 0 16px 40px rgba(15, 23, 42, 0.06);
                overflow-x: auto;
                margin-bottom: 1rem;
            }}
            .equation-kicker {{
                color: {MUTED};
                text-transform: uppercase;
                letter-spacing: 0.08em;
                font-size: 0.74rem;
                margin-bottom: 0.65rem;
            }}
            .equation-line {{
                font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace;
                font-size: 1.02rem;
                line-height: 1.9;
                color: {INK};
                white-space: normal;
                word-break: break-word;
            }}
            .equation-target {{
                font-weight: 700;
                color: {INK};
            }}
            .equation-equals {{
                color: #f97316;
                font-weight: 700;
                margin: 0 0.35rem;
            }}
            .equation-operator {{
                color: #f97316;
                font-weight: 700;
                margin: 0 0.35rem;
            }}
            .equation-coef {{
                color: #0f9f92;
                font-weight: 700;
            }}
            .equation-var {{
                color: {INK};
            }}
            .summary-card {{
                background: linear-gradient(180deg, rgba(239, 246, 255, 0.95), rgba(219, 234, 254, 0.72));
                border: 1px solid rgba(96, 165, 250, 0.24);
                border-radius: 18px;
                padding: 1rem 1.1rem;
                margin: 0.75rem 0 1rem;
            }}
            .summary-title {{
                color: {ACCENT};
                font-weight: 700;
                font-size: 0.92rem;
                text-transform: uppercase;
                letter-spacing: 0.06em;
                margin-bottom: 0.55rem;
            }}
            .summary-card ul {{
                margin: 0;
                padding-left: 1.1rem;
                color: {INK};
            }}
            .summary-card li {{
                margin: 0.32rem 0;
                line-height: 1.55;
            }}
            @media (max-width: 900px) {{
                .landing-grid {{
                    grid-template-columns: 1fr;
                }}
                .section-heading {{
                    display: block;
                }}
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def hero(title: str, subtitle: str, kicker: str = "Global Health Statistics") -> None:
    st.markdown(
        f"""
        <div class="hero-panel">
            <div class="hero-kicker">{kicker}</div>
            <h1>{title}</h1>
            <p class="hero-copy">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def metric_tile(label: str, value: str, note: str) -> None:
    st.markdown(
        f"""
        <div class="metric-tile">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_equation_card(target_var: str, intercept: float, predictor_vars: list[str], params: pd.Series) -> None:
    parts = [
        f'<span class="equation-target">{escape(pretty_label(target_var))}</span>',
        '<span class="equation-equals">=</span>',
        f'<span class="equation-coef">{intercept:.3f}</span>',
    ]

    for var in predictor_vars:
        coef = float(params[var])
        operator = "+" if coef >= 0 else "-"
        parts.append(f'<span class="equation-operator">{operator}</span>')
        parts.append(f'<span class="equation-coef">{abs(coef):.3f}</span>')
        parts.append('<span class="equation-var">x '
                     f'{escape(pretty_label(var))}</span>')

    st.markdown(
        """
        <div class="equation-card">
            <div class="equation-kicker">Prediction Formula</div>
            <div class="equation-line">
        """
        + " ".join(parts)
        + """
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_summary_card(title: str, bullets: list[str]) -> None:
    bullet_html = "".join(f"<li>{escape(item)}</li>" for item in bullets)
    st.markdown(
        f"""
        <div class="summary-card">
            <div class="summary-title">{escape(title)}</div>
            <ul>{bullet_html}</ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


def pretty_label(name: str) -> str:
    return name.replace("_", " ").replace("/", " / ").title()


def numeric_columns(df: pd.DataFrame, exclude: list[str] | None = None) -> list[str]:
    exclude = exclude or []
    return [col for col in df.select_dtypes(include=[np.number]).columns if col not in exclude]


def categorical_columns(df: pd.DataFrame) -> list[str]:
    return df.select_dtypes(include=["object", "category"]).columns.tolist()


def dataset_overview(df: pd.DataFrame) -> dict[str, str]:
    return {
        "countries": f"{df['country'].nunique():,}",
        "time_span": f"{int(df['year'].min())} – {int(df['year'].max())}",
        "avg_life": f"{df['life_expectancy'].mean():.1f} years",
        "variables": f"{df.shape[1]} columns",
    }


def describe_distribution(series: pd.Series) -> str:
    clean = series.dropna()
    if clean.empty:
        return "Not enough data to describe this variable."

    skew = clean.skew()
    q1, q3 = clean.quantile([0.25, 0.75])
    iqr = q3 - q1
    outliers = ((clean < q1 - 1.5 * iqr) | (clean > q3 + 1.5 * iqr)).mean()

    if abs(skew) < 0.5:
        shape = "fairly balanced"
    elif skew > 0:
        shape = "right-skewed, so a small number of high values stretch the distribution"
    else:
        shape = "left-skewed, so a small number of low values stretch the distribution"

    if outliers > 0.08:
        outlier_note = "The box plot suggests noticeable outliers, so median-based comparisons may be more stable than the mean."
    else:
        outlier_note = "Outliers appear limited, so the mean and median should tell a similar story."

    return f"This variable looks {shape}. {outlier_note}"


def correlation_strength(value: float) -> str:
    absolute = abs(value)
    if absolute >= 0.8:
        return "very strong"
    if absolute >= 0.6:
        return "strong"
    if absolute >= 0.4:
        return "moderate"
    if absolute >= 0.2:
        return "weak"
    return "very weak"


def render_navbar():
    st.markdown(
        """
        <style>
            /* Hide Streamlit Sidebar completely */
            [data-testid="collapsedControl"] { display: none !important; }
            [data-testid="stSidebar"] { display: none !important; }
            
            /* Push main content down so navbar doesn't overlap it */
            .stAppViewBlockContainer {
                padding-top: 80px !important;
            }

            /* Fixed Top Navbar */
            .sticky-navbar {
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 60px;
                background-color: rgba(255, 255, 255, 0.85); /* Glassmorphism */
                backdrop-filter: blur(12px);
                -webkit-backdrop-filter: blur(12px);
                border-bottom: 1px solid rgba(226, 232, 240, 0.8);
                z-index: 999999;
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 2rem;
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
            }

            .sticky-navbar a {
                color: #1e293b;
                text-decoration: none;
                font-weight: 600;
                font-size: 1rem;
                padding: 0.5rem 1rem;
                border-radius: 6px;
                transition: all 0.2s ease-in-out;
                font-family: inherit;
            }

            .sticky-navbar a:hover {
                background-color: rgba(37, 99, 235, 0.1);
                color: #2563eb;
            }
        </style>

        <div class="sticky-navbar">
            <a target="_self" href="./">🏠 Home</a>
            <a target="_self" href="Exploratory_Data_Analysis">📊 EDA</a>
            <a target="_self" href="Correlation_&_Regression">📈 Regression</a>
            <a target="_self" href="ANOVA_&_Hypothesis_Testing">🧪 ANOVA</a>
        </div>
        """,
        unsafe_allow_html=True,
    )

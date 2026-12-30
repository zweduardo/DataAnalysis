import streamlit as st

from config import MAX_ROWS
from modules.data_cleaner import clean_data
from modules.data_loader import inspect_upload, load_file
from modules.feature_engineer import feature_recommendations, transform_features
from modules.insight_engine import generate_insights
from modules.profiler import profile_data
from modules.statistical_analysis import (
    categorical_associations,
    correlation_analysis,
    descriptive_statistics,
    group_comparisons,
)
from utils.plot_helpers import boxplot, heatmap, histogram, scatter
from utils.translations import t

st.set_page_config(page_title="DataInsight", page_icon="📊", layout="wide")
try:
    st.markdown(
        f"<style>{open('assets/style.css', encoding='utf-8').read()}</style>",
        unsafe_allow_html=True,
    )
except FileNotFoundError:
    pass


def process(df, lang, target=None, correlation_method="auto"):
    df = df.head(MAX_ROWS).copy()
    profile = profile_data(df)
    cleaned, actions, flags = clean_data(df)
    recommendations, redundant, vif = feature_recommendations(cleaned)
    corr_matrix, correlations = correlation_analysis(cleaned, target, correlation_method)
    groups = group_comparisons(cleaned)
    categorical = categorical_associations(cleaned)
    insights = generate_insights(profile, correlations, groups, redundant, lang)
    return {
        "original": df,
        "cleaned": cleaned,
        "profile": profile,
        "actions": actions,
        "outliers": flags,
        "recommendations": recommendations,
        "redundant": redundant,
        "vif": vif,
        "descriptive": descriptive_statistics(cleaned),
        "corr_matrix": corr_matrix,
        "correlations": correlations,
        "groups": groups,
        "categorical": categorical,
        "insights": insights,
    }


with st.sidebar:
    lang_name = st.selectbox("🌐 Language / Idioma", ["Português (Brasil)", "English"])
    lang = "pt-BR" if lang_name.startswith("Português") else "en"
    st.divider()
    st.subheader("⚙️ " + t("settings", lang))
    show_transform = st.toggle("Feature transformation", value=False)
    correlation_method = st.selectbox(
        "Correlation method",
        ["auto", "pearson", "spearman", "kendall"],
        format_func=lambda v: {
            "auto": "Automatic (Pearson / Spearman)",
            "pearson": "Pearson (linear)",
            "spearman": "Spearman (rank)",
            "kendall": "Kendall (rank)",
        }[v],
        help="Automatic chooses Pearson for approximately normal data and Spearman otherwise.",
    )
    st.divider()
    st.subheader("ℹ️ " + t("about", lang))
    st.caption(t("about_text", lang))

st.title("📊 " + t("app_title", lang))
uploaded = st.file_uploader(
    t("upload", lang), type=["csv", "xlsx", "xls"], help=t("upload_help", lang)
)
if not uploaded:
    st.info(t("no_data", lang))
    st.stop()

try:
    sheets = inspect_upload(uploaded)
    sheet = st.selectbox("Sheet", sheets) if len(sheets) > 1 else sheets[0]
    df = load_file(uploaded, sheet)
except Exception as exc:
    st.error(f"Could not read file: {exc}")
    st.stop()
if len(df) > MAX_ROWS:
    st.warning(f"Dataset limited to the first {MAX_ROWS:,} rows for performance.")

targets = [None] + df.columns.tolist()
target = st.selectbox(
    t("target", lang),
    targets,
    format_func=lambda v: "—" if v is None else v,
    help=t("target_help", lang),
)
cache_key = (uploaded.name, uploaded.size, sheet, target, lang, correlation_method)
if st.session_state.get("cache_key") != cache_key:
    with st.spinner("Processing data automatically…"):
        st.session_state.result = process(df, lang, target, correlation_method)
        st.session_state.cache_key = cache_key
result = st.session_state.result
if show_transform:
    transformed, transformation_log = transform_features(result["cleaned"], scale=True, encode=True)
else:
    transformed, transformation_log = result["cleaned"], []

tabs = st.tabs(
    [
        "🏆 " + t("findings", lang),
        "📁 Upload",
        "🔎 " + t("profiling", lang),
        "🧹 " + t("cleaning", lang),
        "📐 Features",
        "📈 " + t("analysis", lang),
    ]
)
with tabs[0]:
    st.subheader("🏆 " + t("findings", lang))
    finding_count = st.slider(
        "Number of findings to display",
        min_value=1,
        max_value=max(1, min(20, len(result["insights"]))),
        value=min(5, max(1, len(result["insights"]))),
        help="Choose how many of the most relevant automatic findings to show.",
    )
    for index, item in enumerate(result["insights"][:finding_count], 1):
        icons = {"link": "🔗", "repeat": "🔁", "bolt": "⚡", "warning": "⚠️"}
        st.markdown(
            f"<div class='finding'><b>{index}. {icons.get(item['kind'], '📊')} "
            f"{item['text']}</b></div>",
            unsafe_allow_html=True,
        )
        with st.expander(t("technical", lang)):
            st.caption(item["technical"])
    if not result["insights"]:
        st.info(t("no_findings", lang))
    with st.expander("All findings"):
        st.json(result["insights"])
with tabs[1]:
    st.subheader(t("preview", lang))
    st.caption(f"{df.shape[0]:,} × {df.shape[1]:,}")
    st.dataframe(df.head(10), use_container_width=True)
    st.download_button(
        t("download", lang),
        result["cleaned"].to_csv(index=False).encode("utf-8"),
        "datainsight_cleaned.csv",
        "text/csv",
    )
with tabs[2]:
    p = result["profile"]
    cols = st.columns(6)
    for col, label, value in zip(
        cols,
        [
            t("rows", lang),
            t("columns", lang),
            t("numeric", lang),
            t("categorical", lang),
            t("missing", lang),
            t("duplicates", lang),
        ],
        [
            p["shape"][0],
            p["shape"][1],
            len(p["numeric"]),
            len(p["categorical"]),
            f"{p['missing_pct']:.1f}%",
            p["duplicates"],
        ],
        strict=True,
    ):
        col.metric(label, value)
    st.dataframe(p["columns"], use_container_width=True, hide_index=True)
    for alert in p["alerts"]:
        st.warning(alert["text"])
    selected = st.selectbox("Distribution", df.columns)
    if selected in p["numeric"]:
        st.plotly_chart(histogram(df, selected), use_container_width=True)
    else:
        st.bar_chart(df[selected].value_counts().head(15))
with tabs[3]:
    st.subheader(t("cleaning", lang))
    st.dataframe(result["actions"], hide_index=True, use_container_width=True)
    st.caption(
        f"{len(result['cleaned']):,} rows × {len(result['cleaned'].columns):,} "
        "columns after automatic cleaning."
    )
    if st.button(t("reset", lang)):
        st.session_state.cache_key = None
        st.rerun()
    st.dataframe(result["cleaned"].head(10), use_container_width=True)
with tabs[4]:
    st.dataframe(result["recommendations"], hide_index=True, use_container_width=True)
    if not result["redundant"].empty:
        st.warning("Highly redundant features detected")
        st.dataframe(result["redundant"], hide_index=True)
    if not result["vif"].empty:
        st.dataframe(result["vif"], hide_index=True)
    if transformation_log:
        st.success(" · ".join(transformation_log))
        st.dataframe(transformed.head(), use_container_width=True)
with tabs[5]:
    st.subheader("Descriptive statistics")
    st.dataframe(result["descriptive"], use_container_width=True)
    if not result["corr_matrix"].empty:
        st.caption(
            "Heatmap method: "
            + (
                "Spearman (automatic mode)"
                if correlation_method == "auto"
                else correlation_method.title()
            )
        )
        st.plotly_chart(heatmap(result["corr_matrix"]), use_container_width=True)
    st.subheader("Strongest relationships")
    st.dataframe(result["correlations"].head(10), hide_index=True, use_container_width=True)
    st.divider()
    st.subheader("Custom chart")
    chart_type = st.selectbox(
        "Chart type",
        ["None", "Scatter", "Histogram", "Box plot", "Bar chart"],
        help=(
            "The heatmap stays visible by default. "
            "Create another chart only when you choose one here."
        ),
    )
    chart_df = result["cleaned"]
    numeric_cols = chart_df.select_dtypes(include="number").columns.tolist()
    all_cols = chart_df.columns.tolist()
    if chart_type == "Scatter" and len(numeric_cols) >= 2:
        left, right = st.columns(2)
        x = left.selectbox("X axis", numeric_cols, index=0)
        y = right.selectbox("Y axis", numeric_cols, index=1)
        color = st.selectbox(
            "Color / group (optional)",
            [None] + all_cols,
            format_func=lambda v: "None" if v is None else v,
        )
        fig = scatter(chart_df, x, y)
        if color is not None:
            import plotly.express as px

            fig = px.scatter(
                chart_df, x=x, y=y, color=color, trendline="ols", template="plotly_dark"
            )
        st.plotly_chart(fig, use_container_width=True)
    elif chart_type == "Histogram" and numeric_cols:
        column = st.selectbox("Variable", numeric_cols)
        st.plotly_chart(histogram(chart_df, column), use_container_width=True)
    elif chart_type == "Box plot" and numeric_cols:
        value = st.selectbox("Numeric variable", numeric_cols)
        group = st.selectbox(
            "Group (optional)", [None] + all_cols, format_func=lambda v: "None" if v is None else v
        )
        st.plotly_chart(boxplot(chart_df, value, group), use_container_width=True)
    elif chart_type == "Bar chart":
        column = st.selectbox("Category", all_cols)
        limit = st.slider("Maximum categories", 3, 30, 10)
        st.bar_chart(chart_df[column].value_counts().head(limit))
    if not result["groups"].empty:
        st.subheader("Group comparisons")
        st.dataframe(result["groups"], hide_index=True, use_container_width=True)
    if not result["categorical"].empty:
        st.subheader("Categorical associations")
        st.dataframe(result["categorical"], hide_index=True, use_container_width=True)

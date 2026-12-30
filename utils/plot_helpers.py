import plotly.express as px

THEME = {"template": "plotly_dark", "color_continuous_scale": "Tealgrn"}


def histogram(df, column):
    return px.histogram(
        df, x=column, marginal="box", template="plotly_dark", color_discrete_sequence=["#22c55e"]
    )


def scatter(df, x, y):
    return px.scatter(
        df, x=x, y=y, trendline="ols", template="plotly_dark", color_discrete_sequence=["#38bdf8"]
    )


def heatmap(corr):
    return px.imshow(
        corr,
        text_auto=".2f",
        aspect="auto",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        template="plotly_dark",
    )


def boxplot(df, y, x=None):
    return px.box(df, x=x, y=y, points="outliers", template="plotly_dark", color=x)


def bar(frame, x, y):
    return px.bar(frame, x=x, y=y, template="plotly_dark", color_discrete_sequence=["#a78bfa"])

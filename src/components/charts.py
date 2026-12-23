"""Reusable Plotly chart builders with the F1 design system."""
import plotly.graph_objects as go

BG = "#080B12"
CARD = "#151E2C"
GRID = "#283244"
TEXT = "#F5F7FA"
SUB = "#9AA7B8"
ACCENT = "#E10600"

PAPER = dict(
    plot_bgcolor=BG, paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color=TEXT, family="Inter, sans-serif"),
    margin=dict(l=10, r=10, t=30, b=10),
)


def base_layout(**kw) -> dict:
    layout = dict(PAPER)
    layout.update(kw)
    layout.setdefault("xaxis", dict(gridcolor=GRID, zeroline=False))
    layout.setdefault("yaxis", dict(gridcolor=GRID, zeroline=False))
    return layout


def bar_chart(df, x: str, y: str, color: str = ACCENT, title: str = "",
              orientation: str = "v", height: int = 380,
              text: str | None = None, hover: dict | None = None) -> go.Figure:
    fig = go.Figure()
    kwargs = dict(x=df[x], y=df[y], marker_color=color, name=y)
    if orientation == "h":
        kwargs = dict(y=df[x], x=df[y], orientation="h",
                      marker_color=color, name=y)
        fig.add_bar(**kwargs)
    else:
        fig.add_bar(**kwargs)
    if text:
        fig.update_traces(text=df[text], textposition="outside")
    fig.update_layout(**base_layout(
        title=dict(text=title, font=dict(size=14, color=TEXT)),
        height=height, showlegend=False,
        xaxis=dict(title=x, gridcolor=GRID, zeroline=False),
        yaxis=dict(title=y, gridcolor=GRID, zeroline=False),
    ))
    return fig


def line_chart(df, x: str, y_cols: list[str], title: str = "",
               height: int = 360) -> go.Figure:
    fig = go.Figure()
    palette = ["#E10600", "#00A8E8", "#F5C400", "#00A651", "#B14AED", "#FF6B35"]
    for i, col in enumerate(y_cols):
        fig.add_scatter(x=df[x], y=df[col], mode="lines+markers",
                        name=col, line=dict(color=palette[i % len(palette)], width=2),
                        connectgaps=False)
    fig.update_layout(**base_layout(
        title=dict(text=title, font=dict(size=14, color=TEXT)),
        height=height, hovermode="x unified"))
    return fig


def scatter(df, x: str, y: str, color_col: str | None = None,
            title: str = "", height: int = 380, text: str | None = None,
            size_col: str | None = None) -> go.Figure:
    fig = go.Figure()
    if color_col and color_col in df.columns:
        for val, grp in df.groupby(color_col):
            fig.add_scatter(x=grp[x], y=grp[y], mode="markers",
                            name=str(val), text=grp[text] if text else None,
                            marker=dict(size=grp[size_col] if size_col else 10,
                                        color=val if str(val).startswith("#") else None,
                                        opacity=0.85),
                            hovertemplate="%{text}<br>" + x + ": %{x}<br>" + y + ": %{y}<extra>%{fullData.name}</extra>")
    else:
        fig.add_scatter(x=df[x], y=df[y], mode="markers",
                        marker=dict(color=ACCENT, size=10, opacity=0.85))
    fig.update_layout(**base_layout(
        title=dict(text=title, font=dict(size=14, color=TEXT)),
        height=height, hovermode="closest"))
    return fig

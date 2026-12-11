
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.graph_objects as go

from sqlalchemy import text
from src.database.connection import get_engine
from src.config import ASSETS, ASSET_METADATA


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="MarketLens | Market Intelligence",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# DESIGN SYSTEM
# --------------------------------------------------

BACKGROUND = "#08090B"
PANEL = "#101216"
BORDER = "#292E36"
TEXT = "#F1F3F5"
MUTED = "#9299A5"
BLUE = "#4C8DFF"
GREEN = "#22C58B"
RED = "#F05252"
GRID = "#1D2229"


def load_css():
    css_path = (
        Path(__file__).resolve().parents[1]
        / "assets"
        / "style.css"
    )

    if css_path.exists():
        st.markdown(
            f"<style>{css_path.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True
        )


load_css()


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

@st.cache_resource
def database_engine():
    return get_engine()


@st.cache_data(ttl=300)
def get_market_data(symbol):

    query = text("""
        SELECT
            date,
            symbol,
            open,
            high,
            low,
            close,
            adj_close,
            volume,
            dividends,
            stock_splits
        FROM market_prices
        WHERE symbol = :symbol
        ORDER BY date
    """)

    with database_engine().connect() as connection:

        return pd.read_sql(
            query,
            connection,
            params={"symbol": symbol}
        )


# --------------------------------------------------
# CHART CONFIGURATION
# --------------------------------------------------

def configure_chart(fig, height=500):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,

        font=dict(
            family="Arial",
            size=12,
            color=MUTED
        ),

        height=height,

        margin=dict(
            l=20,
            r=65,
            t=25,
            b=25
        ),

        showlegend=False,
        hovermode="x unified",

        hoverlabel=dict(
            bgcolor="#15181D",
            bordercolor=BORDER,
            font_color=TEXT
        ),

        xaxis=dict(
            title=None,
            showgrid=True,
            gridcolor=GRID,
            showline=True,
            linecolor=BORDER,
            zeroline=False,
            rangeslider=dict(visible=False)
        ),

        yaxis=dict(
            title=None,
            side="right",
            showgrid=True,
            gridcolor=GRID,
            showline=True,
            linecolor=BORDER,
            zeroline=False,
            tickformat=",.2f"
        )
    )

    return fig


CHART_CONFIG = {
    "displaylogo": False,
    "scrollZoom": True,
    "responsive": True
}


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.markdown("## MARKETLENS")
st.sidebar.caption("FINANCIAL ANALYTICS TERMINAL")

st.sidebar.divider()

st.sidebar.markdown("### INSTRUMENT")

asset_classes = {
    "All Markets": None,
    "Equities": "equity",
    "Indices": "index",
    "Cryptocurrencies": "crypto",
    "Commodities": "commodity"
}

selected_class = st.sidebar.selectbox(
    "Asset class",
    options=list(asset_classes.keys())
)

available_symbols = [
    symbol
    for symbol, metadata in ASSET_METADATA.items()
    if asset_classes[selected_class] is None
    or metadata[1] == asset_classes[selected_class]
]

symbol = st.sidebar.selectbox(
    "Financial instrument",
    options=available_symbols,
    format_func=lambda s: f"{s} — {ASSETS[s]}"
)

st.sidebar.divider()

st.sidebar.markdown("### CHART SETTINGS")

periods = {
    "1M": 1,
    "3M": 3,
    "6M": 6,
    "1Y": 12,
    "5Y": 60
}

period = st.sidebar.radio(
    "Time range",
    options=list(periods.keys()),
    index=3,
    horizontal=True
)

chart_type = st.sidebar.radio(
    "Chart type",
    ["Candlestick", "Line"]
)

show_volume = st.sidebar.checkbox(
    "Show trading volume",
    value=True
)

show_table = st.sidebar.checkbox(
    "Show historical data",
    value=True
)

st.sidebar.divider()

if st.sidebar.button(
    "Refresh database view",
    width="stretch"
):
    st.cache_data.clear()
    st.rerun()

st.sidebar.caption(
    "SOURCE: YAHOO FINANCE"
)

st.sidebar.caption(
    "DATABASE: POSTGRESQL"
)

st.sidebar.caption(
    "MARKETLENS / V0.1"
)


# --------------------------------------------------
# LOAD AND FILTER MARKET DATA
# --------------------------------------------------

try:

    df = get_market_data(symbol)

except Exception:

    st.error(
        "Database connection failed. "
        "Check that PostgreSQL is running."
    )

    st.stop()


if df.empty:

    st.warning(
        "No historical data is available "
        "for this instrument."
    )

    st.stop()


df["date"] = pd.to_datetime(df["date"])

df = df.sort_values("date").reset_index(drop=True)

start_date = (
    df["date"].max()
    - pd.DateOffset(months=periods[period])
)

filtered = df.loc[
    df["date"] >= start_date
].copy()

filtered = filtered.reset_index(drop=True)

latest = filtered.iloc[-1]
first = filtered.iloc[0]

asset_name, asset_class, currency = ASSET_METADATA[symbol]

price_unit = (
    "pts" if asset_class == "index"
    else currency
)


# --------------------------------------------------
# FINANCIAL METRICS
# --------------------------------------------------

latest_price = latest["close"]

period_high = filtered["high"].max()

period_low = filtered["low"].min()

if first["close"] > 0 and latest_price > 0:

    period_change = (
        latest_price / first["close"] - 1
    ) * 100

    period_change_text = f"{period_change:+.2f}%"

else:

    period_change = None
    period_change_text = "N/A"


if len(df) >= 2:

    previous_price = df.iloc[-2]["close"]

    if previous_price > 0 and latest_price > 0:

        daily_change = (
            latest_price / previous_price - 1
        ) * 100

        daily_change_text = f"{daily_change:+.2f}%"

    else:

        daily_change_text = None

else:

    daily_change_text = None


# --------------------------------------------------
# MAIN HEADER
# --------------------------------------------------

header_left, header_right = st.columns([3, 1])

with header_left:

    st.title("MARKETLENS")

    st.caption(
        "MARKET INTELLIGENCE / HISTORICAL ANALYTICS"
    )

with header_right:

    st.markdown(
        f"""
        <div style="
            text-align: right;
            padding-top: 12px;
            font-family: monospace;
            color: {MUTED};
            font-size: 11px;
            line-height: 1.8;
        ">
            DAILY MARKET DATA<br>
            AS OF {latest['date'].strftime('%d %b %Y').upper()}
        </div>
        """,
        unsafe_allow_html=True
    )

st.divider()


# --------------------------------------------------
# INSTRUMENT HEADER
# --------------------------------------------------

instrument_left, instrument_right = st.columns([3, 1])

with instrument_left:

    st.markdown(
        f"""
        <div style="display:flex; align-items:baseline; gap:14px;">
            <span style="
                font-size:24px;
                font-weight:650;
                color:{TEXT};
                letter-spacing:-0.6px;
            ">
                {symbol}
            </span>
            <span style="
                font-size:15px;
                color:{MUTED};
            ">
                {asset_name}
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

with instrument_right:

    st.markdown(
        f"""
        <div style="
            text-align:right;
            color:{MUTED};
            font-size:12px;
            font-family:monospace;
        ">
            {asset_class.upper()} / {price_unit.upper()}
        </div>
        """,
        unsafe_allow_html=True
    )


# --------------------------------------------------
# KPI PANELS
# --------------------------------------------------

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "LATEST CLOSE",
    f"{latest_price:,.2f}",
    delta=daily_change_text
)

change_color = (
    GREEN if period_change is not None
    and period_change > 0
    else RED if period_change is not None
    and period_change < 0
    else TEXT
)

with col2:

    st.html(
        f"""
        <div style="
            background:#15181D;
            border:1px solid {BORDER};
            border-radius:3px;
            padding:16px 18px;
            min-height:110px;
        ">
            <div style="
                color:{MUTED};
                font-size:11px;
                letter-spacing:0.8px;
                margin-bottom:8px;
            ">
                PRICE CHANGE / {period}
            </div>

            <div style="
                font-family:Consolas, monospace;
                font-size:27px;
                font-weight:600;
                color:{change_color};
            ">
                {period_change_text}
            </div>
        </div>
        """
    )
col3.metric(
    f"PERIOD HIGH / {period}",
    f"{period_high:,.2f}"
)

col4.metric(
    f"PERIOD LOW / {period}",
    f"{period_low:,.2f}"
)


# --------------------------------------------------
# PRICE CHART
# --------------------------------------------------

st.markdown("### PRICE HISTORY")

st.caption(
    f"{symbol}  |  DAILY  |  "
    f"{filtered['date'].min().strftime('%d %b %Y')} — "
    f"{filtered['date'].max().strftime('%d %b %Y')}"
)

if chart_type == "Candlestick":

    fig = go.Figure(

        data=[
            go.Candlestick(
                x=filtered["date"],
                open=filtered["open"],
                high=filtered["high"],
                low=filtered["low"],
                close=filtered["close"],

                increasing_line_color=GREEN,
                decreasing_line_color=RED,
                increasing_fillcolor=GREEN,
                decreasing_fillcolor=RED,

                name=symbol
            )
        ]
    )

else:

    fig = go.Figure(

        data=[
            go.Scatter(
                x=filtered["date"],
                y=filtered["close"],
                mode="lines",

                line=dict(
                    color=BLUE,
                    width=1.7
                ),

                name=symbol,

                hovertemplate=(
                    "%{y:,.2f}<extra></extra>"
                )
            )
        ]
    )


fig = configure_chart(fig, height=520)

fig.update_yaxes(
    title_text=price_unit
)

# Latest price reference line

price_line_color = (

    GREEN
    if len(df) >= 2
    and latest_price >= df.iloc[-2]["close"]

    else RED
    if len(df) >= 2

    else MUTED
)

fig.add_hline(
    y=latest_price,
    line_color=price_line_color,
    line_width=1,
    line_dash="dot",
    opacity=0.7
)

fig.add_annotation(
    xref="paper",
    x=1,
    yref="y",
    y=latest_price,
    text=f"{latest_price:,.2f}",
    showarrow=False,
    xanchor="right",
    bgcolor=price_line_color,
    borderpad=4,
    font=dict(
        color=BACKGROUND,
        family="Consolas",
        size=12
    )
)

st.plotly_chart(
    fig,
    width="stretch",
    config=CHART_CONFIG
)


# --------------------------------------------------
# TRADING VOLUME
# --------------------------------------------------

if show_volume:

    st.markdown("### TRADING VOLUME")

    if filtered["volume"].fillna(0).gt(0).any():

        volume_colors = [

            "#237C61" if close >= open_price
            else "#8C383D"

            for open_price, close in zip(
                filtered["open"],
                filtered["close"]
            )
        ]

        volume_fig = go.Figure(

            data=[
                go.Bar(
                    x=filtered["date"],
                    y=filtered["volume"],
                    marker_color=volume_colors,
                    marker_line_width=0,
                    name="Volume",

                    hovertemplate=(
                        "%{y:,.0f}<extra></extra>"
                    )
                )
            ]
        )

        volume_fig = configure_chart(
            volume_fig,
            height=220
        )

        volume_fig.update_layout(
            bargap=0.15
        )

        volume_fig.update_yaxes(
            tickformat="~s"
        )

        st.plotly_chart(
            volume_fig,
            width="stretch",
            config=CHART_CONFIG
        )

    else:

        st.info(
            "Trading volume is unavailable "
            "or zero for this instrument."
        )


# --------------------------------------------------
# HISTORICAL DATA TABLE
# --------------------------------------------------

if show_table:

    st.markdown("### HISTORICAL MARKET DATA")

    st.caption(
        f"{len(filtered):,} DAILY OBSERVATIONS"
    )

    display_df = filtered[
        [
            "date",
            "open",
            "high",
            "low",
            "close",
            "adj_close",
            "volume"
        ]
    ].sort_values(
        "date",
        ascending=False
    )

    st.dataframe(
        display_df,

        width="stretch",
        hide_index=True,
        height=380,

        column_config={

            "date": st.column_config.DateColumn(
                "DATE",
                format="YYYY-MM-DD"
            ),

            "open": st.column_config.NumberColumn(
                "OPEN",
                format="%.2f"
            ),

            "high": st.column_config.NumberColumn(
                "HIGH",
                format="%.2f"
            ),

            "low": st.column_config.NumberColumn(
                "LOW",
                format="%.2f"
            ),

            "close": st.column_config.NumberColumn(
                "CLOSE",
                format="%.2f"
            ),

            "adj_close": st.column_config.NumberColumn(
                "ADJ. CLOSE",
                format="%.2f"
            ),

            "volume": st.column_config.NumberColumn(
                "VOLUME",
                format="%d"
            )
        }
    )

    st.download_button(
        label="Export historical data (CSV)",

        data=display_df.to_csv(
            index=False
        ).encode("utf-8"),

        file_name=f"{symbol}_{period}_market_data.csv",

        mime="text/csv"
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

footer_left, footer_right = st.columns([3, 1])

with footer_left:

    st.caption(
        "MARKETLENS  /  "
        "YAHOO FINANCE  /  "
        "POSTGRESQL  /  "
        "HISTORICAL DATA"
    )

    st.caption(
        "For educational and analytical purposes. "
        "Latest daily observations may be incomplete. "
        "Price changes exclude dividend reinvestment."
    )

with footer_right:

    st.markdown(
        f"""
        <div style="
            text-align:right;
            font-family:monospace;
            color:{MUTED};
            font-size:11px;
        ">
            {len(df):,} STORED OBSERVATIONS<br>
            DAILY FREQUENCY
        </div>
        """,
        unsafe_allow_html=True
    )

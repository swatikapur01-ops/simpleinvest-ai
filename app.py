
import streamlit as st
import yfinance as yf
import requests
import pandas as pd
import numpy as np
from datetime import datetime

# ==========================================
# SIMPLEINVEST AI
# ==========================================

st.set_page_config(
    page_title="SimpleInvest AI",
    page_icon="📈",
    layout="wide"
)

st.title("📈 SIMPLEINVEST AI")
st.subheader("Investing made simpler for everyone")

st.write(
    "Understand stocks, market trends, company financials "
    "and investment risks in simple language."
)

st.info(
    "Educational research tool only. Not personalized "
    "financial advice. No guaranteed returns."
)

# ==========================================
# STOCK LIST
# ==========================================

stocks = {
    "NVIDIA": "NVDA",
    "Apple": "AAPL",
    "Microsoft": "MSFT",
    "Tesla": "TSLA",
    "AMD": "AMD",
    "Amazon": "AMZN",
    "Meta": "META",
    "Alphabet (Google)": "GOOGL",
    "Shopify (Canada)": "SHOP.TO",
    "Royal Bank (Canada)": "RY.TO",
    "TD Bank (Canada)": "TD.TO",
    "Enbridge (Canada)": "ENB.TO",
    "Intel": "INTC",
    "Broadcom": "AVGO",
    "ARM": "ARM",
    "Palantir": "PLTR",
    "Oracle": "ORCL",
    "Salesforce": "CRM",
    "Coinbase": "COIN",
    "Robinhood": "HOOD",
    "SoFi": "SOFI",
    "S&P 500 ETF": "SPY",
    "Nasdaq 100 ETF": "QQQ",
    "Vanguard S&P 500 ETF": "VOO"
}

# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("MY STOCK RESEARCH")

company = st.sidebar.selectbox(
    "Choose a stock or ETF",
    list(stocks.keys())
)

ticker = stocks[company]

# Test Alpha Vantage connection
if st.sidebar.button("TEST FINANCIAL DATA CONNECTION"):

    api_key = st.secrets["ALPHA_VANTAGE_API_KEY"]

    test_url = "https://www.alphavantage.co/query"

    test_params = {
        "function": "OVERVIEW",
        "symbol": "IBM",
        "apikey": api_key
    }

    try:
        response = requests.get(
            test_url,
            params=test_params,
            timeout=20
        )

        result = response.json()

        if result.get("Symbol"):
            st.sidebar.success("API connection successful!")
            st.sidebar.write(
                "Company: " + result.get("Name", "IBM")
            )
            st.sidebar.write(
                "Revenue: " +
                str(result.get("RevenueTTM", "Unavailable"))
            )

        else:
            st.sidebar.warning(
                "API responded, but the overview data was not returned."
            )
            st.sidebar.write(result)

    except Exception as error:
        st.sidebar.error(str(error))


st.sidebar.caption("Select a company to begin your research.")

# ==========================================
# DATA RETRIEVAL
# ==========================================

@st.cache_data(ttl=900, show_spinner=False)
def get_stock_data(symbol):

    stock = yf.Ticker(symbol)

    # Historical price data
    try:
        history = stock.history(
            period="5y",
            interval="1d",
            auto_adjust=True
        )
        history_status = "Historical price data retrieved."
    except Exception as error:
        history = pd.DataFrame()
        history_status = (
            f"Historical data error: {type(error).__name__}: {error}"
        )

    # Company financial information
    info = {}
    financial_status = ""

    try:
        info = stock.info

        if not isinstance(info, dict):
            info = {}

        if len(info) > 0:
            financial_status = (
                f"Financial data retrieved: {len(info)} fields."
            )
        else:
            financial_status = (
                "Yahoo Finance returned no company financial information."
            )

    except Exception as error:
        financial_status = (
            f"Financial data unavailable: "
            f"{type(error).__name__}: {error}"
        )

    return history, info, history_status, financial_status


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def display_money(value, currency):

    if value is None or pd.isna(value):
        return "Unavailable"

    return f"{currency} {value:,.2f}"


def display_percentage(value):

    if value is None or pd.isna(value):
        return "Unavailable"

    return f"{value * 100:.2f}%"


def get_trend(positive, negative):

    if positive:
        return "POSITIVE"

    if negative:
        return "WEAK"

    return "MIXED"


# ==========================================
# MAIN STOCK ANALYSIS
# ==========================================

st.header(f"{company} ({ticker})")

with st.spinner("Researching your selected stock..."):

    history, info, history_status, financial_status = (
        get_stock_data(ticker)
    )

if history.empty or "Close" not in history.columns:

    st.error("We could not retrieve historical stock prices.")

    st.write(history_status)

    st.warning(
        "Please try again later. The data provider may be "
        "temporarily unavailable."
    )

    st.stop()


close = history["Close"].dropna()

if len(close) < 200:

    st.error("Not enough historical data to calculate all indicators.")

    st.stop()


# ==========================================
# PRICE AND TECHNICAL INDICATORS
# ==========================================

currency = info.get(
    "currency",
    "CAD" if ticker.endswith(".TO") else "USD"
)

current_price = float(close.iloc[-1])

ma20 = close.rolling(20).mean()
ma50 = close.rolling(50).mean()
ma200 = close.rolling(200).mean()

# RSI

change = close.diff()

gains = change.clip(lower=0)
losses = -change.clip(upper=0)

average_gain = gains.rolling(14).mean()
average_loss = losses.rolling(14).mean()

rs = average_gain / average_loss.replace(0, np.nan)

rsi = 100 - (100 / (1 + rs))

latest_rsi = rsi.iloc[-1]

# ==========================================
# HISTORICAL RISK
# ==========================================

daily_returns = close.pct_change().dropna()

volatility = daily_returns.std() * np.sqrt(252) * 100

running_peak = close.cummax()

drawdown = (close / running_peak) - 1

maximum_drawdown = drawdown.min() * 100

if volatility < 20:
    risk = "LOW"
elif volatility < 35:
    risk = "MODERATE"
elif volatility < 55:
    risk = "HIGH"
else:
    risk = "VERY HIGH"

# ==========================================
# TIMEFRAME ANALYSIS
# ==========================================

short_positive = (
    current_price > ma20.iloc[-1]
    and ma20.iloc[-1] > ma50.iloc[-1]
)

short_negative = (
    current_price < ma20.iloc[-1]
    and ma20.iloc[-1] < ma50.iloc[-1]
)

medium_positive = ma50.iloc[-1] > ma200.iloc[-1]

medium_negative = ma50.iloc[-1] < ma200.iloc[-1]

year_return = (
    close.iloc[-1] / close.iloc[-253] - 1
)

long_positive = (
    current_price > ma200.iloc[-1]
    and year_return > 0
)

long_negative = (
    current_price < ma200.iloc[-1]
    and year_return < 0
)

short_term = get_trend(short_positive, short_negative)

medium_term = get_trend(medium_positive, medium_negative)

long_term = get_trend(long_positive, long_negative)

trends = [short_term, medium_term, long_term]

positive_count = trends.count("POSITIVE")
weak_count = trends.count("WEAK")

if positive_count == 3:
    market_direction = "BULLISH"
elif weak_count == 3:
    market_direction = "BEARISH"
elif positive_count > weak_count:
    market_direction = "LEANING BULLISH"
elif weak_count > positive_count:
    market_direction = "LEANING BEARISH"
else:
    market_direction = "MIXED"

# ==========================================
# OVERALL RESEARCH ASSESSMENT
# ==========================================

if positive_count == 3 and risk in ["LOW", "MODERATE"]:

    assessment = "STRONG RESEARCH CANDIDATE"

    explanation = (
        "All three historical trend indicators are positive. "
        "Continue researching the company's financial performance "
        "and valuation."
    )

elif weak_count >= 2:

    assessment = "WATCH CAREFULLY"

    explanation = (
        "At least two timeframe indicators are weak. "
        "Investigate the reasons before considering an investment."
    )

elif risk in ["HIGH", "VERY HIGH"]:

    assessment = "REVIEW RISK"

    explanation = (
        "This stock has experienced substantial historical "
        "price fluctuations. Understand the risk before investing."
    )

else:

    assessment = "RESEARCH FURTHER"

    explanation = (
        "The indicators are mixed. More research is needed "
        "before reaching a conclusion."
    )

# ==========================================
# DASHBOARD
# ==========================================

st.divider()

st.header("1. YOUR STOCK OVERVIEW")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Latest available price",
    display_money(current_price, currency)
)

col2.metric(
    "Historical risk",
    risk
)

col3.metric(
    "Market direction",
    market_direction
)

st.caption(
    "Price is the latest available observation retrieved from "
    "Yahoo Finance. Data may be delayed or incomplete."
)

# ==========================================
# STOCK TRENDS
# ==========================================

st.divider()

st.header("2. UNDERSTAND THE STOCK TRENDS")

col1, col2, col3 = st.columns(3)

col1.metric("Short-term", short_term)
col2.metric("Medium-term", medium_term)
col3.metric("Long-term", long_term)

st.write("**What do these timeframes mean?**")

st.write(
    "- Short-term: approximately the last month of trading trends."
)

st.write(
    "- Medium-term: relationship between the 50-day and "
    "200-day moving averages."
)

st.write(
    "- Long-term: current price compared with its 200-day "
    "average and approximately one-year return."
)

# ==========================================
# RISK ANALYSIS
# ==========================================

st.divider()

st.header("3. UNDERSTAND YOUR RISK")

col1, col2 = st.columns(2)

col1.metric(
    "Annualized historical volatility",
    f"{volatility:.2f}%"
)

col2.metric(
    "Maximum historical drawdown",
    f"{maximum_drawdown:.2f}%"
)

st.write(
    "**What does this mean?**"
)

st.write(
    "Volatility measures how much a stock's price has "
    "historically moved. Higher volatility means larger "
    "price fluctuations."
)

st.write(
    "Maximum drawdown measures the largest historical "
    "decline from a previous price peak."
)

st.caption(
    "Historical risk measurements do not predict future losses. "
    "Risk categories are simplified screening labels."
)

# ==========================================
# RSI
# ==========================================

st.divider()

st.header("4. STOCK MOMENTUM")

if pd.isna(latest_rsi):

    st.write("RSI is currently unavailable.")

else:

    st.metric("Relative Strength Index (RSI)", f"{latest_rsi:.2f}")

    if latest_rsi >= 70:

        st.write(
            "Momentum is relatively strong. The stock may be "
            "overbought according to this indicator."
        )

    elif latest_rsi <= 30:

        st.write(
            "Momentum is relatively weak. The stock may be "
            "oversold according to this indicator."
        )

    else:

        st.write(
            "Momentum is between the commonly used "
            "overbought and oversold levels."
        )

st.caption(
    "RSI is a technical indicator, not a buy or sell signal."
)

# ==========================================
# COMPANY FINANCIAL HEALTH
# ==========================================

st.divider()

st.header("5. COMPANY FINANCIAL HEALTH")

st.write(
    "These figures help you understand how a company "
    "is performing financially."
)

st.caption(financial_status)

revenue_growth = info.get("revenueGrowth")
profit_margin = info.get("profitMargins")
debt_equity = info.get("debtToEquity")
pe_ratio = info.get("trailingPE")
current_ratio = info.get("currentRatio")

def financial_metric(label, value, description, percent=False):

    if value is None or pd.isna(value):

        st.metric(label, "Unavailable")

    else:

        if percent:
            formatted = display_percentage(value)
        else:
            formatted = f"{value:.2f}"

        st.metric(label, formatted)

    st.caption(description)


c1, c2, c3 = st.columns(3)

with c1:

    financial_metric(
        "Revenue growth",
        revenue_growth,
        "Shows whether company sales are growing.",
        True
    )

with c2:

    financial_metric(
        "Profit margin",
        profit_margin,
        "Shows how much revenue remains as profit.",
        True
    )

with c3:

    financial_metric(
        "Debt-to-equity",
        debt_equity,
        "Compares company debt with shareholder equity."
    )

c4, c5 = st.columns(2)

with c4:

    financial_metric(
        "P/E ratio",
        pe_ratio,
        "Compares share price with company earnings."
    )

with c5:

    financial_metric(
        "Current ratio",
        current_ratio,
        "Helps assess short-term financial liquidity."
    )

st.caption(
    "Financial figures may be delayed, unavailable or from "
    "different reporting periods. ETFs do not have the same "
    "company financial metrics as individual businesses. "
    "A low P/E does not automatically mean a stock is cheap."
)

if len(info) == 0:

    st.warning(
        "The financial information provider returned no company "
        "details. Historical price analysis may still work. "
        "This is a data availability issue, not proof that the "
        "company has no financial information."
    )

# ==========================================
# RESEARCH CONCLUSION
# ==========================================

st.divider()

st.header("6. SIMPLEINVEST AI RESEARCH SUMMARY")

st.subheader(assessment)

st.write(explanation)

st.write("**Your research snapshot:**")

st.write(f"- Stock: {company} ({ticker})")
st.write(f"- Historical risk: {risk}")
st.write(f"- Market direction: {market_direction}")
st.write(f"- Short-term trend: {short_term}")
st.write(f"- Medium-term trend: {medium_term}")
st.write(f"- Long-term trend: {long_term}")

st.info(
    "This is an automated historical screening result. "
    "It is not a personalized recommendation to buy, sell "
    "or hold a stock."
)

# ==========================================
# HISTORICAL PRICE CHART
# ==========================================

st.divider()

st.header("7. HISTORICAL STOCK PRICE CHART")

chart_data = pd.DataFrame({
    "Stock price": close,
    "20-day average": ma20,
    "50-day average": ma50,
    "200-day average": ma200
})

st.line_chart(chart_data)

# ==========================================
# BEGINNER INVESTING SCHOOL
# ==========================================

st.divider()

st.header("8. LEARN INVESTING")

with st.expander("What does BULLISH mean?"):

    st.write(
        "Bullish means prices or market sentiment are generally "
        "moving upward."
    )

with st.expander("What does BEARISH mean?"):

    st.write(
        "Bearish means prices or market sentiment are generally "
        "moving downward."
    )

with st.expander("What does MIXED mean?"):

    st.write(
        "Mixed means different indicators are giving different "
        "signals. There is no clear overall direction."
    )

with st.expander("What is RSI?"):

    st.write(
        "RSI measures recent price momentum. It is commonly "
        "used to identify relatively strong or weak momentum."
    )

with st.expander("What is a moving average?"):

    st.write(
        "A moving average calculates the average share price "
        "over a selected number of trading days. Investors "
        "use it to study price trends."
    )

with st.expander("What is a P/E ratio?"):

    st.write(
        "The price-to-earnings ratio compares a company's "
        "share price with its earnings per share."
    )

with st.expander("What is volatility?"):

    st.write(
        "Volatility measures how much a share price has "
        "historically fluctuated."
    )

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "SimpleInvest AI | Investing education and historical research"
)

st.caption(
    f"Analysis generated: {datetime.now().strftime('%d %B %Y, %I:%M %p')}"
)

st.warning(
    "SimpleInvest AI is an educational tool, not a registered "
    "investment adviser. It does not provide personalized "
    "investment advice, execute trades or guarantee returns. "
    "Always conduct your own research."
)

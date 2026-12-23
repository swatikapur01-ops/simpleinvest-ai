
import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="SimpleInvest AI",
    page_icon="📈",
    layout="wide"
)

st.title("📈 SimpleInvest AI")
st.subheader("Investing made simpler for everyone")
st.write(
    "Understand stocks, company financial health, market trends "
    "and investment risks in everyday language."
)

st.info(
    "Educational research only. This app does not provide "
    "personalized financial advice or guarantee returns."
)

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
    "Broadcom": "AVGO",
    "Palantir": "PLTR",
    "Oracle": "ORCL",
    "Intel": "INTC",
    "Coinbase": "COIN",
    "Robinhood": "HOOD",
    "SoFi": "SOFI",
    "S&P 500 ETF": "SPY",
    "Nasdaq 100 ETF": "QQQ",
    "Vanguard S&P 500 ETF": "VOO"
}

st.sidebar.header("Stock selection")

company = st.sidebar.selectbox(
    "Choose a company or ETF",
    list(stocks.keys())
)

ticker = stocks[company]

@st.cache_data(ttl=900)

@st.cache_data(ttl=900)
def get_stock_data(symbol):
    stock = yf.Ticker(symbol)
    history = stock.history(period="5y", auto_adjust=True)

    try:
        info = stock.info
        if not isinstance(info, dict):
            info = {}
        financial_status = f"Yahoo returned {len(info)} financial fields."
    except Exception as e:
        info = {}
        financial_status = f"Yahoo error: {type(e).__name__}: {e}"

    return history, info, financial_status

    stock = yf.Ticker(symbol)
history = stock.history(period="5y", auto_adjust=True)

try:
    info = stock.info
    if not isinstance(info, dict):
        info = {}
    financial_status = f"Yahoo returned {len(info)} financial fields."
except Exception as e:
    info = {}
    financial_status = f"Yahoo error: {type(e).__name__}: {e}"

return history, info, financial_status

def money(value, currency):
    if value is None or pd.isna(value):
        return "Unavailable"
    return f"{currency} {value:,.2f}"

def percentage(value):
    if value is None or pd.isna(value):
        return "Unavailable"
    return f"{value * 100:.1f}%"

with st.spinner("Researching your selected stock..."):
    try:
        history, info, financial_status = get_stock_data(ticker)
        currency = info.get("currency", "USD")
        st.caption(financial_status)

        if history.empty or len(history) < 200:
            st.error("Not enough historical data is available for this stock.")
            st.stop()

        close = history["Close"].dropna()

        currency = info.get("currency", "USD")

        current_price = float(close.iloc[-1])

        ma20 = close.rolling(20).mean()
        ma50 = close.rolling(50).mean()
        ma200 = close.rolling(200).mean()

        # RSI calculation
        change = close.diff()
        gains = change.clip(lower=0)
        losses = -change.clip(upper=0)

        avg_gain = gains.rolling(14).mean()
        avg_loss = losses.rolling(14).mean()

        rs = avg_gain / avg_loss.replace(0, np.nan)
        rsi = 100 - (100 / (1 + rs))
        latest_rsi = rsi.iloc[-1]

        # Historical risk
        daily_returns = close.pct_change().dropna()
        volatility = daily_returns.std() * np.sqrt(252) * 100

        running_peak = close.cummax()
        drawdown = (close / running_peak) - 1
        max_drawdown = drawdown.min() * 100

        if volatility < 20:
            risk = "LOW"
        elif volatility < 35:
            risk = "MODERATE"
        elif volatility < 55:
            risk = "HIGH"
        else:
            risk = "VERY HIGH"

        # Timeframe trends
        short_positive = (
            current_price > ma20.iloc[-1]
            and ma20.iloc[-1] > ma50.iloc[-1]
        )

        medium_positive = ma50.iloc[-1] > ma200.iloc[-1]

        year_return = (
            close.iloc[-1] / close.iloc[-253] - 1
        ) if len(close) >= 253 else np.nan

        long_positive = (
            current_price > ma200.iloc[-1]
            and year_return > 0
        ) if not pd.isna(year_return) else current_price > ma200.iloc[-1]

        def trend_label(positive, negative):
            if positive:
                return "POSITIVE"
            if negative:
                return "WEAK"
            return "MIXED"

        short_term = trend_label(
            short_positive,
            current_price < ma20.iloc[-1]
            and ma20.iloc[-1] < ma50.iloc[-1]
        )

        medium_term = trend_label(
            medium_positive,
            ma50.iloc[-1] < ma200.iloc[-1]
        )

        long_term = trend_label(
            long_positive,
            current_price < ma200.iloc[-1]
            and (pd.isna(year_return) or year_return < 0)
        )

        positive_count = [
            short_term,
            medium_term,
            long_term
        ].count("POSITIVE")

        weak_count = [
            short_term,
            medium_term,
            long_term
        ].count("WEAK")

        if positive_count == 3:
            direction = "BULLISH"
        elif weak_count == 3:
            direction = "BEARISH"
        elif positive_count > weak_count:
            direction = "LEANING BULLISH"
        elif weak_count > positive_count:
            direction = "LEANING BEARISH"
        else:
            direction = "MIXED"

        # Financial information
        revenue_growth = info.get("revenueGrowth")
        profit_margin = info.get("profitMargins")
        debt_equity = info.get("debtToEquity")
        pe_ratio = info.get("trailingPE")
        current_ratio = info.get("currentRatio")

        st.divider()

        st.header(f"{company} ({ticker})")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Latest historical price",
            money(current_price, currency)
        )

        col2.metric("Historical risk", risk)

        col3.metric("Market direction", direction)

        st.caption(
            "Price and indicators use downloaded historical data. "
            "They are not guaranteed to be live."
        )

        st.divider()

        # Stock research
        st.header("1. Stock research")

        st.write(
            f"**Short-term:** {short_term}  \n"
            f"**Medium-term:** {medium_term}  \n"
            f"**Long-term:** {long_term}"
        )

        st.write(
            f"**RSI:** {latest_rsi:.1f} "
            "(A momentum indicator, not a buy or sell instruction.)"
        )

        st.write(
            f"**Annualized historical volatility:** {volatility:.1f}%"
        )

        st.write(
            f"**Maximum historical drawdown:** {max_drawdown:.1f}%"
        )

        st.subheader("Research interpretation")

        if positive_count == 3 and risk in ["LOW", "MODERATE"]:
            assessment = "STRONG RESEARCH CANDIDATE"
            explanation = (
                "All three historical trend indicators are positive "
                "and measured volatility is not in the high categories. "
                "Further company research is still necessary."
            )
        elif weak_count >= 2:
            assessment = "WATCH CAREFULLY"
            explanation = (
                "At least two timeframe indicators are weak. "
                "Investigate the reasons before making an investment decision."
            )
        elif risk in ["HIGH", "VERY HIGH"]:
            assessment = "REVIEW RISK"
            explanation = (
                "Historical price fluctuations have been substantial. "
                "Consider whether this level of risk suits your circumstances."
            )
        else:
            assessment = "RESEARCH FURTHER"
            explanation = (
                "The indicators are mixed. More research is needed "
                "before reaching a conclusion."
            )

        st.success(assessment)
        st.write(explanation)

        # Financial health
        st.divider()
        st.header("2. Company financial health")

        def show_financial(label, value, description, is_percent=False):
            if value is None:
                st.metric(label, "Unavailable")
            else:
                display_value = (
                    percentage(value)
                    if is_percent
                    else f"{value:.2f}"
                )
                st.metric(label, display_value)
            st.caption(description)

        c1, c2, c3 = st.columns(3)

        with c1:
            show_financial(
                "Revenue growth",
                revenue_growth,
                "Shows whether company sales are growing.",
                True
            )

        with c2:
            show_financial(
                "Profit margin",
                profit_margin,
                "Shows how much revenue is retained as profit.",
                True
            )

        with c3:
            show_financial(
                "Debt-to-equity",
                debt_equity,
                "Compares debt with shareholder equity."
            )

        c4, c5 = st.columns(2)

        with c4:
            show_financial(
                "P/E ratio",
                pe_ratio,
                "Compares share price with earnings."
            )

        with c5:
            show_financial(
                "Current ratio",
                current_ratio,
                "Helps assess short-term financial liquidity."
            )

        st.caption(
            "Financial metrics may be unavailable, delayed or from "
            "different reporting periods. Compare companies within "
            "the same industry. A low P/E does not automatically mean "
            "a stock is cheap."
        )

        # Price chart
        st.divider()
        st.header("3. Historical price chart")

        chart_data = pd.DataFrame({
            "Share price": close,
            "20-day average": ma20,
            "50-day average": ma50,
            "200-day average": ma200
        })

        st.line_chart(chart_data)

        # Beginner education
        st.divider()
        st.header("4. Learn before you invest")

        with st.expander("What does bullish mean?"):
            st.write(
                "Bullish means prices or market sentiment are "
                "generally moving upward."
            )

        with st.expander("What does bearish mean?"):
            st.write(
                "Bearish means prices or market sentiment are "
                "generally moving downward."
            )

        with st.expander("What is RSI?"):
            st.write(
                "RSI measures recent price momentum. It is often "
                "used to identify unusually strong or weak momentum. "
                "It cannot predict what happens next."
            )

        with st.expander("What is volatility?"):
            st.write(
                "Volatility measures how much a share price has "
                "historically moved. Higher volatility means larger "
                "price fluctuations."
            )

        with st.expander("What is a P/E ratio?"):
            st.write(
                "The price-to-earnings ratio compares a company's "
                "share price with its earnings per share."
            )

        st.divider()

        st.warning(
            "SimpleInvest AI is an educational research tool, not "
            "a registered investment adviser. Its indicators are "
            "simplified, historical and not personalized investment "
            "recommendations. Always do your own research."
        )

    except Exception as error:
        st.error("We could not complete this stock analysis.")
        st.write("Please try again later.")
        st.caption(str(error))

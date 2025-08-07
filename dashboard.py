
import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
import plotly.graph_objs as go
from datetime import datetime
from pathlib import Path

st.set_page_config(page_title="ValueRadar", page_icon="📡", layout="wide")

st.markdown("# 📡 ValueRadar — Undervalued Stocks with Growth Potential")
st.caption("MVP • Data source: Yahoo Finance via yfinance • For research/education only")

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
UNIVERSE_CSV = DATA_DIR / "universe.csv"

DEFAULT_UNIVERSE = [
    ("AAPL","Apple Inc.","USA","NASDAQ"),
    ("MSFT","Microsoft Corporation","USA","NASDAQ"),
    ("GOOGL","Alphabet Inc. (Class A)","USA","NASDAQ"),
    ("AMZN","Amazon.com, Inc.","USA","NASDAQ"),
    ("META","Meta Platforms, Inc.","USA","NASDAQ"),
    ("NVDA","NVIDIA Corporation","USA","NASDAQ"),
    ("JNJ","Johnson & Johnson","USA","NYSE"),
    ("PG","Procter & Gamble Company","USA","NYSE"),
    ("KO","Coca-Cola Company","USA","NYSE"),
    ("PEP","PepsiCo, Inc.","USA","NASDAQ"),
    ("XOM","Exxon Mobil Corporation","USA","NYSE"),
    ("JPM","JPMorgan Chase & Co.","USA","NYSE"),
    ("BRK-B","Berkshire Hathaway Inc. Class B","USA","NYSE"),
    ("PFE","Pfizer Inc.","USA","NYSE"),
    ("MRK","Merck & Co., Inc.","USA","NYSE"),
    ("DIS","Walt Disney Company","USA","NYSE"),
    ("V","Visa Inc.","USA","NYSE"),
    ("MA","Mastercard Incorporated","USA","NYSE"),
    ("NFLX","Netflix, Inc.","USA","NASDAQ"),
    ("SAP.DE","SAP SE","Europe","XETRA"),
    ("SIE.DE","Siemens AG","Europe","XETRA"),
    ("OR.PA","L'Oréal S.A.","Europe","EURONEXT PARIS"),
    ("AIR.PA","Airbus SE","Europe","EURONEXT PARIS"),
    ("ASML.AS","ASML Holding N.V.","Europe","EURONEXT AMSTERDAM"),
    ("NESN.SW","Nestlé S.A.","Europe","SIX SWISS"),
    ("HSBA.L","HSBC Holdings plc","Europe","LSE"),
    ("BP.L","BP p.l.c.","Europe","LSE"),
]

def ensure_universe_exists():
    if not UNIVERSE_CSV.exists():
        df = pd.DataFrame(DEFAULT_UNIVERSE, columns=["Ticker","Name","Region","Market"])
        df.to_csv(UNIVERSE_CSV, index=False)

@st.cache_data
def load_universe():
    ensure_universe_exists()
    df = pd.read_csv(UNIVERSE_CSV)
    df["Ticker"] = df["Ticker"].str.strip()
    return df

@st.cache_data(ttl=60*30)
def fetch_info(tickers):
    results = []
    for t in tickers:
        try:
            info = yf.Ticker(t).info
            price = info.get("currentPrice") or info.get("regularMarketPrice")
            target = info.get("targetMeanPrice")
            upside = None
            if price and target and price > 0:
                upside = 100.0 * (target - price) / price

            high52 = info.get("fiftyTwoWeekHigh")
            low52 = info.get("fiftyTwoWeekLow")
            pos52 = None
            if high52 and low52 and high52 != low52 and price:
                pos52 = (price - low52) / (high52 - low52)

            results.append({
                "Ticker": t,
                "Name": info.get("shortName"),
                "Exchange": info.get("exchange"),
                "Sector": info.get("sector"),
                "Price": price,
                "Target Price": target,
                "Upside %": upside,
                "P/E": info.get("trailingPE"),
                "Fwd P/E": info.get("forwardPE"),
                "PEG": info.get("pegRatio"),
                "P/B": info.get("priceToBook"),
                "ROE": info.get("returnOnEquity"),
                "Debt/Equity": info.get("debtToEquity"),
                "Beta": info.get("beta"),
                "52w Low": low52,
                "52w High": high52,
                "52w Pos": pos52,
                "Market Cap": info.get("marketCap"),
                "Country": info.get("country"),
                "Currency": info.get("currency"),
                "Recommendation": info.get("recommendationKey"),
            })
        except Exception as e:
            results.append({"Ticker": t, "error": str(e)})
    return pd.DataFrame(results)

@st.cache_data(ttl=60*30)
def fetch_history(ticker, period="1y", interval="1d"):
    try:
        hist = yf.download(ticker, period=period, interval=interval, progress=False)
        hist = hist.reset_index()
        return hist
    except Exception:
        return pd.DataFrame()

uni = load_universe()

st.sidebar.header("🔍 Filters")
regions = st.sidebar.multiselect(
    "Regions", sorted(uni["Region"].unique()), default=sorted(uni["Region"].unique())
)
markets = st.sidebar.multiselect(
    "Markets", sorted(uni["Market"].unique()), default=sorted(uni["Market"].unique())
)

sel = uni[uni["Region"].isin(regions) & uni["Market"].isin(markets)].copy()
tickers = sel["Ticker"].tolist()
st.sidebar.write(f"Universe size: **{len(tickers)}** tickers")
if len(tickers) == 0:
    st.stop()

df = fetch_info(tickers)

def zscore(series):
    s = pd.to_numeric(series, errors="coerce")
    return (s - s.mean(skipna=True)) / (s.std(skipna=True) + 1e-9)

val_score = (
    (-zscore(df["P/E"])) + (-zscore(df["P/B"])) + (-zscore(df["PEG"].clip(upper=5)))
) / 3.0
qual_score = (zscore(df["ROE"]) + (-zscore(df["Debt/Equity"]))) / 2.0
mom_score = zscore(df["52w Pos"])
up_score = zscore(df["Upside %"])

df["Valuation Score"] = val_score
df["Quality Score"] = qual_score
df["Momentum Score"] = mom_score
df["Upside Score"] = up_score

w_val = st.sidebar.slider("Weight: Valuation", 0.0, 1.0, 0.35, 0.05)
w_qual = st.sidebar.slider("Weight: Quality", 0.0, 1.0, 0.25, 0.05)
w_mom = st.sidebar.slider("Weight: Momentum", 0.0, 1.0, 0.20, 0.05)
w_up = st.sidebar.slider("Weight: Analyst Upside", 0.0, 1.0, 0.20, 0.05)

norm = max(w_val + w_qual + w_mom + w_up, 1e-9)
df["Score"] = (w_val*df["Valuation Score"] + w_qual*df["Quality Score"] + w_mom*df["Momentum Score"] + w_up*df["Upside Score"]) / norm

min_upside = st.sidebar.slider("Min Upside (%)", -50, 200, 5, 5)
max_pe = st.sidebar.slider("Max P/E (trailing)", 0, 200, 60, 5)
sector_filter = st.sidebar.multiselect("Sectors", sorted([s for s in df["Sector"].dropna().unique()]), default=None)

view = df.copy()
view = view[(view["Upside %"].fillna(-999) >= min_upside) & (view["P/E"].fillna(0) <= max_pe)]
if sector_filter and len(sector_filter) > 0:
    view = view[view["Sector"].isin(sector_filter)]

from pathlib import Path as _P
# Reattach region/market info
uni_small = uni[["Ticker","Region","Market"]]
view = view.merge(uni_small, on="Ticker", how="left")

st.subheader("Top candidates")
st.caption("Tip: click a row to visualize the price chart below. Use the sidebar to tune weights/filters.")
cols = ["Ticker","Name","Sector","Region","Market","Price","Target Price","Upside %","P/E","P/B","PEG","ROE","Debt/Equity","52w Pos","Score"]
view_display = view[cols].sort_values("Score", ascending=False)
st.dataframe(view_display, use_container_width=True, height=420)

st.markdown("---")
left, right = st.columns([2, 1])
with left:
    sel_t = st.selectbox("📈 Select a ticker to chart", view_display["Ticker"].tolist())
    period = st.selectbox("Period", ["6mo","1y","2y","5y","10y"], index=1)
    hist = fetch_history(sel_t, period=period, interval="1d")
    if not hist.empty:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=hist["Date"], y=hist["Close"], name="Close"))
        fig.update_layout(
            title=f"{sel_t} — price history",
            xaxis_title="Date", yaxis_title="Price", height=420, margin=dict(l=10,r=10,t=50,b=10)
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No historical data found.")

with right:
    st.subheader("Export")
    csv = view_display.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download CSV", csv, file_name="valueradar_candidates.csv", mime="text/csv")
    st.write("")
    st.write("**Embed mode:** add `?embed=true` to the app URL to hide Streamlit chrome.")

st.markdown("---")
st.caption("Disclaimer: This is not investment advice. Do your own research.")


# 📡 ValueRadar

**ValueRadar** je interaktivní Streamlit dashboard, který pomáhá najít **podhodnocené akcie s růstovým potenciálem** na amerických i evropských trzích.  
*MVP • Data: Yahoo Finance (yfinance) • Pouze pro výzkum/edukaci.*

## 🚀 Funkce
- Kombinovaný **skórovací model**: Valuation (P/E, P/B, PEG), Quality (ROE, Debt/Equity), Momentum (52w pozice), Analyst Upside
- **Filtry** podle regionu, trhu, sektoru, P/E, minimálního upside
- **Interaktivní graf** ceny s výběrem období
- **Export** výsledků do CSV
- **Embed** do webu (`?embed=true`)

## 🧩 Instalace
```bash
pip install -r requirements.txt
streamlit run dashboard.py
```

## 🌐 Nasazení (Streamlit Community Cloud)
1. Nahraj repository na GitHub (např. `tomezzz3/ValueRadar`).
2. Na https://streamlit.io/cloud propoj GitHub a vyber repository.
3. Aplikace se sama vybuildí a poběží na adrese `https://<tvuj-app>.streamlit.app`.

## 🔗 Embed do webu
```html
<iframe src="https://<tvuj-app>.streamlit.app/?embed=true" width="100%" height="800" style="border:none;"></iframe>
```

## 🧰 Úprava universa
V souboru `data/universe.csv` je startovní seznam tickerů (USA + Evropa). Můžeš ho **rozšířit** o další tickery a trhy – stačí přidat řádky.

Sloupce: `Ticker,Name,Region,Market`

## ⚠️ Poznámky
- `yfinance` neobsahuje všechna fundamentální data pro všechny tickery – chybějící hodnoty jsou ošetřeny.
- Doporučuji škálovat na placené API (Finnhub, EODHD, Polygon) pro vyšší spolehlivost a coverage.

## 🧾 Licence
MIT

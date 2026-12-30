# MACD Trading Signal

Technical indicator and historical backtesting web application for Indian stocks (NSE/BSE), built with Python and Streamlit.

**Live Application:** [macd-trading-signal.streamlit.app](https://macd-trading-signal-rjmbmsa5g5r3xted8bszs9.streamlit.app/)

---

## Disclaimer

> **Educational & Informational Use Only:** This application is built for learning Python, financial data visualization, and technical-indicator exploration. It does **not** constitute financial or investment advice, and makes no claims regarding profitability or predictive accuracy.

---

## Key Features (Verified from Source)

- **Indian Equity Lookup & Data Fetching:** Searches NSE/BSE companies (`indian_stocks.csv`, `update_stock_list.py`) and fetches OHLCV & quote/fundamental snapshots (`data_fetch.py`).
- **MACD Signal Engine:** Computes MACD, signal line, histogram, and `BUY`/`SELL` crossover signals (`macd_logic.py`).
- **Historical Backtesting Summary:** Evaluates historical signal pairs in `backtest.py` (`backtest_signals`, `get_trade_history`) to summarize completed trade counts and historical P/L metrics.
- **Interactive Charts:** Multi-panel Plotly price and MACD visualizations rendered in a wide-layout Streamlit interface (`app.py`).

## Technology Stack

- **Language & App Framework:** Python 3, Streamlit
- **Data & Analysis:** Pandas, NumPy, `yfinance`, `smartapi-python`, `pyotp`
- **Visualization:** Plotly, Matplotlib

## Project Structure

```text
├── app.py                  # Main Streamlit interface (MarketDesk India)
├── macd_logic.py           # MACD calculation & signal generation
├── backtest.py             # Historical signal backtesting helpers
├── data_fetch.py           # Stock data & company lookup functions
├── update_stock_list.py    # Refreshes indian_stocks.csv
├── indian_stocks.csv       # NSE/BSE ticker dataset
├── requirements.txt        # Python dependencies
└── run_app.sh              # macOS/Linux setup & launch script
```

## Installation & Running Locally

### Option 1: Quick Launch (macOS / Linux)

```bash
git clone https://github.com/modiprince508-ctrl/macd-trading-signal.git
cd macd-trading-signal
chmod +x run_app.sh
./run_app.sh
```

### Option 2: Manual Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deployment

Hosted on Streamlit Community Cloud at [macd-trading-signal.streamlit.app](https://macd-trading-signal-rjmbmsa5g5r3xted8bszs9.streamlit.app/).

## Author

Built and maintained by **Prince Modi** — [Portfolio](https://princemodi.vercel.app/) · [GitHub](https://github.com/modiprince508-ctrl)

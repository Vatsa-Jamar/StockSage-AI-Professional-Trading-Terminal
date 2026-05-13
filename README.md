# 📈 StockSage AI — Professional Trading Terminal

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Flask](https://img.shields.io/badge/Framework-Flask-lightgrey)
![yfinance](https://img.shields.io/badge/Data-Yahoo%20Finance-green)
![Status](https://img.shields.io/badge/Status-V3%20Complete-success)

**StockSage AI** is a full-stack, professional-grade market scanner and technical/fundamental analysis terminal. Built with a sleek "Dark Terminal" aesthetic, it acts as your personal AI financial analyst. It fetches real-time market data, calculates complex financial metrics, and provides actionable, human-readable trading decisions.

---

## 🚀 What Does It Do? (In Simple Words)
Instead of staring at messy spreadsheets and confusing charts, StockSage AI does the heavy lifting for you:
1. **Search any stock:** Enter a ticker (like `RELIANCE.NS` or `AAPL`), and it instantly reads the last 60 days of price action and years of financial reports.
2. **Read the "AI Summary":** It gives you a plain-English summary of whether the business is healthy and if the stock price is ready to go up.
3. **Scan the Market:** Don't know what to buy? Click "Scan Market Now," and the engine will rapidly check 60 top Indian (NSE) stocks to find the best trading setups of the day, complete with exact Entry, Stop-Loss, and Target prices.

---

## ✨ Key Features

### 1. 📊 Technical Analysis Engine (Short-Term Momentum)
When you search for a stock, the app calculates its short-term price momentum:
* **RSI (14):** Checks if a stock is "Overbought" (too expensive right now) or "Oversold" (a potential bargain).
* **20-Day SMA:** Checks if the current price is trending above its recent 20-day average.
* **Volume Spike:** Detects unusual trading activity (when big players are buying in).
* **5-Day Trend:** Uses math (linear regression) to see the exact angle of the recent price trend.
* **Interactive Chart:** Displays a beautiful, interactive 30-day price history chart using `Chart.js`.

### 2. 🏢 Company Intelligence Dashboard (Long-Term Fundamentals - V3)
This feature digs into the company's actual bank accounts and financial health across 5 pillars, giving a score out of 100:
* **Growth Engine:** Analyzes Revenue and Profit growth over multiple years (CAGR).
* **Profitability:** Checks Net Profit Margins, Return on Equity (ROE), and Return on Capital Employed (ROCE).
* **Valuation:** Tells you if the stock is cheap or expensive using PE, PB, and PEG ratios.
* **Balance Sheet Stability:** Checks Debt-to-Equity and current ratios to ensure the company isn't going bankrupt.
* **Cash Flow Health:** Ensures the company is generating *real* cash, not just paper profits.
* **Shareholding Pattern:** Shows exactly who owns the company (Founders, Institutions, or the Retail Public).
* **🎓 Built-in Dictionary:** Click the `ℹ` icon next to any metric to learn exactly what it means and why it matters in simple terms.

### 3. ⚡ Pro Market Scanner (Automated Stock Picking)
* Scans a built-in universe of **60 highly liquid NSE stocks** simultaneously.
* Ranks them using a custom "Pro Score" that combines trend strength, stability, and volume.
* **Best Trade Today:** Highlights the absolute #1 stock setup.
* **Trade Blueprints:** Automatically calculates risk-managed trade setups including **Entry Price**, **Stop-Loss** (to protect your money), and **Targets (T1 & T2)**.

### 4. 💻 Professional UI/UX
* **Terminal Dark Theme:** Easy on the eyes for day traders, featuring glowing cyan and yellow accents.
* **Dynamic Progress Bars & Badges:** Instantly know if a metric is Strong (Green), Moderate (Yellow), or Weak (Red).
* **Auto-Refresh:** Keep your terminal open and let it auto-refresh prices every 60 seconds.

---

## 🛠️ Technology Stack
* **Backend:** Python 3, Flask (Web Framework)
* **Data Fetching:** `yfinance` (Yahoo Finance API), `pandas`, `numpy` (for math and data manipulation)
* **Frontend:** Vanilla HTML5, CSS3, JavaScript (No heavy frameworks like React needed)
* **Charting:** `Chart.js`
* **Concurrency:** `concurrent.futures` (Makes the 60-stock market scanner run incredibly fast by checking multiple stocks at the exact same time).

---

## ⚙️ How to Install & Run in VS Code

Follow these exact steps to get the terminal running on your computer.

### Step 1: Prepare your folder
Ensure your files are placed in this exact structure:
```text
StockSage_Project/
│
├── app.py                # The main Python backend file
├── requirements.txt      # List of required Python libraries
│
├── static/               
│   ├── script.js         # Frontend logic and API calls
│   └── style.css         # Terminal Dark styling
│
└── templates/            
    └── index.html        # The main website structure
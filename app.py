"""
StockSage AI — Flask backend (PRO + V3 FUNDAMENTALS)
Complete Integrated Version
"""

from flask import Flask, render_template, request, jsonify
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime
import concurrent.futures

app = Flask(__name__)

# ──────────────────────────────────────────────
# CONSTANTS & CONFIGURATION
# ──────────────────────────────────────────────

# NSE STOCK UNIVERSE (60 liquid NSE stocks)
NSE_UNIVERSE = [
    "RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS",
    "HINDUNILVR.NS", "SBIN.NS", "BHARTIARTL.NS", "KOTAKBANK.NS", "ITC.NS",
    "LT.NS", "AXISBANK.NS", "ASIANPAINT.NS", "MARUTI.NS", "TITAN.NS",
    "SUNPHARMA.NS", "WIPRO.NS", "ULTRACEMCO.NS", "BAJFINANCE.NS", "NESTLEIND.NS",
    "HCLTECH.NS", "TECHM.NS", "POWERGRID.NS", "NTPC.NS", "ONGC.NS",
    "TATAMOTORS.NS", "TATASTEEL.NS", "JSWSTEEL.NS", "HINDALCO.NS", "COALINDIA.NS",
    "ADANIENT.NS", "ADANIPORTS.NS", "BAJAJFINSV.NS", "BAJAJ-AUTO.NS", "HEROMOTOCO.NS",
    "EICHERMOT.NS", "BRITANNIA.NS", "DABUR.NS", "MARICO.NS", "GODREJCP.NS",
    "DIVISLAB.NS", "CIPLA.NS", "DRREDDY.NS", "APOLLOHOSP.NS", "MUTHOOTFIN.NS",
    "PIIND.NS", "PIDILITIND.NS", "BERGEPAINT.NS", "INDIGO.NS", "TRENT.NS",
    "ZOMATO.NS", "NYKAA.NS", "PAYTM.NS", "DMART.NS", "IRCTC.NS",
    "TATACONSUM.NS", "HAVELLS.NS", "VOLTAS.NS", "SIEMENS.NS", "ABB.NS",
]

# METRIC INFO DICTIONARY
METRIC_INFO = {
    "revenue": {
        "what": "Revenue is the total money a company earns from its business activities before any expenses.",
        "why": "Revenue growth tells you if the business is expanding. Consistently rising revenue means growing demand for its products or services.",
        "ideal": "Year-over-year growth of 10–20%+ is considered healthy for most sectors.",
        "impact": "Rising revenue supports a BUY decision as it shows business expansion and market share gains."
    },
    "net_profit": {
        "what": "Net Profit is what remains after all expenses, taxes, and interest are paid — it's the actual earnings of the company.",
        "why": "Profit growth is the ultimate measure of business health. A company that grows revenue but shrinks profits is a warning sign.",
        "ideal": "Consistent profit growth of 10–15%+ annually is a positive indicator.",
        "impact": "Growing net profit strongly supports a BUY decision as it directly increases shareholder value."
    },
    "ebitda_margin": {
        "what": "EBITDA Margin shows how much profit a company makes from operations before interest and taxes, as a percentage of revenue.",
        "why": "It removes the effects of financing and accounting decisions, giving a cleaner view of operational efficiency.",
        "ideal": "Above 20% is considered strong. Below 10% may indicate thin margins or operational inefficiency.",
        "impact": "High and improving EBITDA margins signal strong pricing power and cost control, which is bullish."
    },
    "roe": {
        "what": "Return on Equity (ROE) measures how much profit a company generates for every rupee of shareholder money invested.",
        "why": "It's a key measure of management effectiveness. High ROE means the company is using your money efficiently.",
        "ideal": "Above 15% is strong. Warren Buffett looks for companies with ROE consistently above 20%.",
        "impact": "High ROE supports a BUY — it means management is compounding shareholder wealth effectively."
    },
    "roce": {
        "what": "Return on Capital Employed (ROCE) measures how efficiently a company uses ALL its capital — both equity and debt — to generate profit.",
        "why": "It's considered even more comprehensive than ROE as it accounts for borrowed money too.",
        "ideal": "Above 18% is excellent. ROCE above the cost of capital (usually 8–12%) creates shareholder value.",
        "impact": "High ROCE means the business earns more than it costs to operate — a key BUY signal."
    },
    "npm": {
        "what": "Net Profit Margin is the percentage of revenue that converts to actual profit after all costs.",
        "why": "It tells you how efficiently a company runs its business. Higher margins mean more money flowing to shareholders.",
        "ideal": "Varies by sector. IT companies often see 15–25%, while retail may be 2–5%. Trend matters more than absolute level.",
        "impact": "Expanding margins are bullish — they signal pricing power, cost discipline, or economies of scale."
    },
    "pe": {
        "what": "Price-to-Earnings (PE) ratio tells you how much you're paying for every ₹1 of the company's earnings.",
        "why": "It's the most widely used valuation metric. A high PE means the market expects high future growth; low PE may mean undervaluation.",
        "ideal": "Below 15 is often considered cheap, 15–25 is fair, above 35 may be expensive. Compare with sector peers.",
        "impact": "Low PE relative to peers or historical averages is a BUY signal — you're getting more earnings per rupee invested."
    },
    "pb": {
        "what": "Price-to-Book (PB) ratio compares the stock price to the company's net asset value (what it owns minus what it owes).",
        "why": "Helps identify if you're paying a fair price for the company's underlying assets.",
        "ideal": "Below 1 may indicate undervaluation (or distress). 1–3 is normal. Above 5 is very premium.",
        "impact": "Low PB can signal a value opportunity, especially when combined with high ROE."
    },
    "peg": {
        "what": "PEG Ratio is the PE ratio divided by the earnings growth rate. It adjusts valuation for the company's growth speed.",
        "why": "A high PE company can still be cheap if it grows fast enough. PEG normalizes for this.",
        "ideal": "Below 1 is considered undervalued for the growth rate. Above 2 may be expensive.",
        "impact": "PEG below 1 is a strong BUY signal — you're paying less than the growth rate justifies."
    },
    "de": {
        "what": "Debt-to-Equity ratio shows how much debt a company has relative to shareholder equity.",
        "why": "High debt means higher financial risk — if profits fall, the company may struggle to pay interest.",
        "ideal": "Below 0.5 is conservative. 0.5–1.5 is normal. Above 2 requires caution.",
        "impact": "Low D/E is a BUY signal — it means the company is financially resilient with a strong balance sheet."
    },
    "interest_coverage": {
        "what": "Interest Coverage Ratio shows how many times a company can pay its interest expense from operating profits.",
        "why": "It measures the safety margin for debt payments. Low coverage means high default risk.",
        "ideal": "Above 5x is very safe. 2–5x is acceptable. Below 2x is risky.",
        "impact": "High interest coverage supports BUY — the company comfortably handles its debt obligations."
    },
    "current_ratio": {
        "what": "Current Ratio compares current assets to current liabilities, measuring short-term liquidity.",
        "why": "It shows if a company can pay its short-term bills without selling assets or borrowing.",
        "ideal": "Above 2 is strong. 1–2 is adequate. Below 1 signals potential liquidity issues.",
        "impact": "High current ratio supports BUY — the company has strong financial flexibility in the short term."
    },
    "operating_cash_flow": {
        "what": "Operating Cash Flow is the actual cash generated from the company's core business operations.",
        "why": "Profits can be manipulated through accounting; cash cannot. Positive OCF means the business genuinely generates cash.",
        "ideal": "Consistently positive and growing OCF is ideal. OCF should ideally exceed net profit.",
        "impact": "Strong positive OCF is a key BUY indicator — it confirms that reported profits are backed by real cash."
    },
    "free_cash_flow": {
        "what": "Free Cash Flow is cash left after paying for capital expenditures — money available for dividends, buybacks, or reinvestment.",
        "why": "FCF is the 'true profit' of a business. Companies with high FCF can reward shareholders generously.",
        "ideal": "Positive and growing FCF is excellent. FCF yield above 4% is attractive.",
        "impact": "High FCF strongly supports a BUY — it signals a cash-generating machine that can create shareholder value."
    },
    "promoter_holding": {
        "what": "Promoter Holding % is the percentage of shares owned by the company's founders or controlling shareholders.",
        "why": "High promoter holding shows the founders have skin in the game and are aligned with minority shareholders.",
        "ideal": "Above 50% is considered high and positive. Below 25% may raise governance concerns.",
        "impact": "Rising promoter holding is a BUY signal — insiders are increasing their stake, showing confidence in the business."
    },
    "fii_holding": {
        "what": "FII/Institutional Holding % is the share owned by large professional investors like mutual funds, insurance companies, and foreign investors.",
        "why": "Institutional investors do deep research before investing. High institutional ownership signals quality and credibility.",
        "ideal": "Rising institutional ownership is positive. Sudden exits can be a warning sign.",
        "impact": "High and rising institutional holding supports BUY — 'smart money' is backing this stock."
    },
    "revenue_cagr": {
        "what": "Revenue CAGR is the Compound Annual Growth Rate of revenue over multiple years — the consistent growth rate per year.",
        "why": "CAGR smooths out year-to-year volatility to show the underlying growth trajectory of the business.",
        "ideal": "Above 15% is high growth. 8–15% is moderate. Below 5% is slow growth.",
        "impact": "High revenue CAGR supports BUY — it means the business is steadily expanding its market presence."
    },
    "profit_cagr": {
        "what": "Profit CAGR is the Compound Annual Growth Rate of net profit — how fast earnings have grown per year.",
        "why": "Earnings growth is the primary driver of long-term stock prices. Consistent profit CAGR creates wealth.",
        "ideal": "Above 15% is excellent. 8–15% is solid. Below 5% is weak.",
        "impact": "High profit CAGR is a strong BUY signal — earnings compounding at high rates creates significant shareholder value over time."
    }
}

# ──────────────────────────────────────────────
# TECHNICAL ANALYSIS ENGINE
# ──────────────────────────────────────────────

def calculate_rsi(prices, period=14):
    delta = prices.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(window=period, min_periods=period).mean()
    avg_loss = loss.rolling(window=period, min_periods=period).mean()
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return round(float(rsi.iloc[-1]), 2)

def calculate_sma(prices, period=20):
    sma = prices.rolling(window=period).mean()
    return round(float(sma.iloc[-1]), 4)

def detect_volume_spike(volumes):
    avg_volume = volumes[:-1].mean()
    current_volume = volumes.iloc[-1]
    ratio = current_volume / avg_volume if avg_volume > 0 else 1
    return bool(ratio >= 1.5), round(float(ratio), 2)

def detect_uptrend(prices, days=5):
    recent = prices.iloc[-days:].values
    x = np.arange(len(recent))
    slope = np.polyfit(x, recent, 1)[0]
    return bool(slope > 0), round(float(slope), 4)

def compute_score(rsi, current_price, sma, volume_spike, uptrend):
    score = 0
    reasoning = []
    if rsi < 30:
        score += 30
        reasoning.append(f"RSI {rsi} is oversold (<30) → +30 pts (bullish)")
    elif rsi > 70:
        score -= 30
        reasoning.append(f"RSI {rsi} is overbought (>70) → -30 pts (bearish)")
    else:
        reasoning.append(f"RSI {rsi} is neutral (30–70) → 0 pts")
    if current_price > sma:
        score += 20
        reasoning.append(f"Price ₹{current_price:.2f} is above 20-day SMA ₹{sma:.2f} → +20 pts (bullish)")
    else:
        score -= 20
        reasoning.append(f"Price ₹{current_price:.2f} is below 20-day SMA ₹{sma:.2f} → -20 pts (bearish)")
    if volume_spike:
        score += 20
        reasoning.append("Volume spike detected (>1.5× avg) → +20 pts (strong interest)")
    else:
        reasoning.append("No significant volume spike → 0 pts")
    if uptrend:
        score += 20
        reasoning.append("5-day price trend is rising → +20 pts (momentum)")
    else:
        score -= 10
        reasoning.append("5-day price trend is falling → -10 pts (weakness)")
    if score >= 60:
        decision = "STRONG BUY"
    elif score >= 40:
        decision = "BUY"
    elif score >= 20:
        decision = "HOLD"
    else:
        decision = "SELL"
    return score, decision, reasoning

def detect_trend_intelligence(prices):
    recent = prices.iloc[-10:].values
    slope_all = np.polyfit(np.arange(len(recent)), recent, 1)[0]
    pct_change_5d = (recent[-1] - recent[-5]) / recent[-5] * 100 if len(recent) >= 5 else 0

    if slope_all > 0 and pct_change_5d > 1.5:
        return "Strong Uptrend"
    elif slope_all > 0 and pct_change_5d > 0:
        return "Weak Uptrend"
    elif abs(pct_change_5d) < 0.5:
        return "Sideways"
    else:
        return "Downtrend"

def rsi_momentum(prices, period=14):
    delta = prices.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(window=period, min_periods=period).mean()
    avg_loss = loss.rolling(window=period, min_periods=period).mean()
    rs = avg_gain / avg_loss
    rsi_series = 100 - (100 / (1 + rs))
    rsi_series = rsi_series.dropna()
    if len(rsi_series) >= 3:
        prev = float(rsi_series.iloc[-3])
        curr = float(rsi_series.iloc[-1])
        if curr > prev + 2:
            return "Rising", round(curr, 1)
        elif curr < prev - 2:
            return "Falling", round(curr, 1)
    return "Stable", round(float(rsi_series.iloc[-1]), 1)

def stability_score(prices):
    recent = prices.iloc[-20:]
    cv = recent.std() / recent.mean() * 100
    if cv < 2:
        return 15, "Very Stable"
    elif cv < 4:
        return 10, "Stable"
    elif cv < 7:
        return 5, "Moderate"
    else:
        return 0, "Volatile"

def compute_pro_score(prices, volumes):
    current_price = float(prices.iloc[-1])
    sma = float(prices.rolling(20).mean().iloc[-1])
    volume_spike, vol_ratio = detect_volume_spike(volumes)
    uptrend, slope = detect_uptrend(prices, 5)
    trend = detect_trend_intelligence(prices)
    mom_direction, current_rsi = rsi_momentum(prices)
    stab_pts, stab_label = stability_score(prices)

    components = {}

    trend_pts = {"Strong Uptrend": 25, "Weak Uptrend": 15, "Sideways": 5, "Downtrend": 0}
    components["trend"] = trend_pts.get(trend, 5)

    mom_pts = {"Rising": 20, "Stable": 10, "Falling": 0}
    rsi_zone_bonus = 5 if 40 <= current_rsi <= 65 else 0
    components["momentum"] = min(mom_pts.get(mom_direction, 10) + rsi_zone_bonus, 20)

    if vol_ratio >= 2.0:
        components["volume"] = 20
    elif vol_ratio >= 1.5:
        components["volume"] = 15
    elif vol_ratio >= 1.3:
        components["volume"] = 10
    else:
        components["volume"] = 5

    pct_above = (current_price - sma) / sma * 100
    if pct_above > 3:
        components["sma"] = 20
    elif pct_above > 0:
        components["sma"] = 15
    elif pct_above > -2:
        components["sma"] = 8
    else:
        components["sma"] = 0

    components["stability"] = stab_pts

    total = sum(components.values())

    if total >= 80:
        classification = "HIGH CONVICTION BUY"
    elif total >= 60:
        classification = "BUY"
    elif total >= 40:
        classification = "WATCHLIST"
    else:
        classification = "AVOID"

    return total, classification, components, trend, mom_direction, current_rsi, vol_ratio, stab_label

def generate_human_reason(trend, mom_direction, vol_ratio, classification, score):
    trend_sentences = {
        "Strong Uptrend": "This stock is moving strongly higher, showing a clear and consistent upward direction over recent sessions.",
        "Weak Uptrend": "This stock is gradually climbing higher, though the upward movement is mild and not yet very powerful.",
        "Sideways": "This stock is moving sideways without a strong directional bias, suggesting a consolidation phase.",
        "Downtrend": "This stock has been under selling pressure recently, with prices trending lower."
    }

    if vol_ratio >= 2.0:
        vol_sentence = "Trading activity is surging well above normal levels, indicating strong and unusual market interest."
    elif vol_ratio >= 1.5:
        vol_sentence = "Buying interest is picking up with above-average volume confirming the price move."
    elif vol_ratio >= 1.3:
        vol_sentence = "Volume is slightly elevated, suggesting growing interest from traders and investors."
    else:
        vol_sentence = "Volume is at normal levels, so there is no unusual activity to confirm the move yet."

    mom_sentences = {
        "Rising": "Momentum indicators are improving and building positive strength, which is a healthy sign.",
        "Stable": "Momentum is steady, suggesting the stock is in a balanced state without extreme readings.",
        "Falling": "Momentum is weakening, which could mean the current move is losing steam."
    }

    if classification == "HIGH CONVICTION BUY":
        conclusion = "Overall, this stock shows very strong signals across multiple factors — it stands out as a high-quality opportunity."
    elif classification == "BUY":
        conclusion = "Overall, this stock shows solid potential for short-term gains with favorable risk-reward."
    elif classification == "WATCHLIST":
        conclusion = "This stock is worth monitoring closely — wait for stronger confirmation before entering."
    else:
        conclusion = "At this time, the signals are not favorable — it is better to wait on the sidelines."

    return f"{trend_sentences.get(trend, '')} {vol_sentence} {mom_sentences.get(mom_direction, '')} {conclusion}"

def compute_trade_setup(prices):
    current_price = float(prices.iloc[-1])
    recent_low = float(prices.iloc[-5:].min())

    stop_pct = current_price * 0.975
    stop_loss = round(max(stop_pct, recent_low * 0.99), 2)

    risk = current_price - stop_loss
    risk_pct = round((risk / current_price) * 100, 2)

    target1 = round(current_price + (risk * 1.5), 2)
    target2 = round(current_price + (risk * 2.5), 2)

    return {
        "entry": round(current_price, 2),
        "stop_loss": stop_loss,
        "target1": target1,
        "target2": target2,
        "risk_pct": risk_pct
    }

def compute_confidence(score, trend, mom_direction, vol_ratio):
    strong_signals = 0
    if trend == "Strong Uptrend":
        strong_signals += 1
    if mom_direction == "Rising":
        strong_signals += 1
    if vol_ratio >= 1.5:
        strong_signals += 1
    if score >= 70:
        strong_signals += 1

    if strong_signals >= 3:
        return "High"
    elif strong_signals >= 2:
        return "Medium"
    else:
        return "Low"

def light_backtest(prices):
    if len(prices) < 10:
        return "Insufficient data"

    check_price = float(prices.iloc[-8])
    forward_price = float(prices.iloc[-5])
    fwd_return = (forward_price - check_price) / check_price * 100

    if fwd_return > 1.5:
        return "Recent signals have worked well"
    elif fwd_return > 0:
        return "Recent signals showed mixed results"
    else:
        return "Recent signals were weak — extra caution advised"

def scan_single_stock(ticker):
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period="45d")
        hist = hist.dropna(subset=["Close", "Volume"])  # <-- FIX: Added dropna to handle missing Indian data

        if hist.empty or len(hist) < 22:
            return None

        prices = hist["Close"]
        volumes = hist["Volume"]
        current_price = float(prices.iloc[-1])

        score, classification, components, trend, mom_dir, rsi_val, vol_ratio, stab = compute_pro_score(prices, volumes)

        conditions_met = sum([
            trend in ["Strong Uptrend", "Weak Uptrend"],
            40 <= rsi_val <= 70,
            vol_ratio >= 1.3,
            mom_dir == "Rising"
        ])

        if conditions_met < 2:
            return None

        setup = compute_trade_setup(prices)
        reason = generate_human_reason(trend, mom_dir, vol_ratio, classification, score)
        confidence = compute_confidence(score, trend, mom_dir, vol_ratio)
        validation = light_backtest(prices)

        try:
            name = stock.info.get("shortName", ticker.replace(".NS", ""))
        except Exception:
            name = ticker.replace(".NS", "")

        return {
            "stock": ticker,
            "name": name,
            "price": round(current_price, 2),
            "score": score,
            "classification": classification,
            "trend": trend,
            "momentum": mom_dir,
            "rsi": rsi_val,
            "volume_ratio": round(vol_ratio, 2),
            "stability": stab,
            "confidence": confidence,
            "reason": reason,
            "entry": setup["entry"],
            "stop_loss": setup["stop_loss"],
            "target1": setup["target1"],
            "target2": setup["target2"],
            "risk_pct": setup["risk_pct"],
            "validation": validation,
            "conditions_met": conditions_met,
            "components": components
        }

    except Exception:
        return None

# ──────────────────────────────────────────────
# FUNDAMENTAL ANALYSIS ENGINE (V3)
# ──────────────────────────────────────────────

def safe_val(val, decimals=2):
    try:
        v = float(val)
        return round(v, decimals) if not (v != v) else None
    except Exception:
        return None

def get_yoy_trend(values):
    clean = [v for v in values if v is not None]
    if len(clean) < 2:
        return "Insufficient Data"
    diffs = [clean[i+1] - clean[i] for i in range(len(clean)-1)]
    pos = sum(1 for d in diffs if d > 0)
    neg = sum(1 for d in diffs if d < 0)
    if pos >= len(diffs):
        return "Increasing"
    elif neg >= len(diffs):
        return "Declining"
    return "Stable"

def compute_cagr(start, end, years):
    try:
        if start and end and start > 0 and years > 0:
            return round(((end / start) ** (1 / years) - 1) * 100, 2)
    except Exception:
        pass
    return None

def evaluate_metric(metric, value):
    rules = {
        "roe":           [(15, "Strong", "green"), (8, "Moderate", "yellow"), (0, "Weak", "red")],
        "roce":          [(18, "Strong", "green"), (10, "Moderate", "yellow"), (0, "Weak", "red")],
        "npm":           [(15, "Strong", "green"), (8, "Moderate", "yellow"), (0, "Weak", "red")],
        "pe":            [(0, "Undervalued", "green"), (20, "Fairly Valued", "yellow"), (35, "Overvalued", "red")],
        "pb":            [(0, "Undervalued", "green"), (2, "Fairly Valued", "yellow"), (5, "Overvalued", "red")],
        "de":            [(0, "Low Risk", "green"), (1, "Moderate", "yellow"), (2, "High Risk", "red")],
        "current_ratio": [(2, "Strong", "green"), (1, "Moderate", "yellow"), (0, "Weak", "red")],
        "interest_cov":  [(5, "Strong", "green"), (2, "Moderate", "yellow"), (0, "Weak", "red")],
    }
    if metric not in rules or value is None:
        return "Neutral", "gray"

    r = rules[metric]
    if metric in ("pe", "pb"):
        if value < r[1][0]:
            return r[0][1], r[0][2]
        elif value < r[2][0]:
            return r[1][1], r[1][2]
        else:
            return r[2][1], r[2][2]
    else:
        if value >= r[0][0]:
            return r[0][1], r[0][2]
        elif value >= r[1][0]:
            return r[1][1], r[1][2]
        else:
            return r[2][1], r[2][2]

def compute_fundamental_score(metrics):
    score = 0
    breakdown = {}

    prof = 0
    roe = metrics.get("roe")
    roce = metrics.get("roce")
    npm = metrics.get("npm")
    if roe is not None: prof += 9 if roe >= 15 else (6 if roe >= 8 else 2)
    if roce is not None: prof += 9 if roce >= 18 else (6 if roce >= 10 else 2)
    if npm is not None: prof += 7 if npm >= 15 else (4 if npm >= 8 else 1)
    breakdown["profitability"] = min(prof, 25)

    growth = 0
    rev_cagr = metrics.get("revenue_cagr")
    profit_cagr = metrics.get("profit_cagr")
    if rev_cagr is not None: growth += 12 if rev_cagr >= 15 else (8 if rev_cagr >= 8 else 3)
    if profit_cagr is not None: growth += 13 if profit_cagr >= 15 else (8 if profit_cagr >= 8 else 3)
    breakdown["growth"] = min(growth, 25)

    val = 0
    pe = metrics.get("pe")
    pb = metrics.get("pb")
    peg = metrics.get("peg")
    if pe is not None: val += 8 if pe < 15 else (5 if pe < 25 else 1)
    if pb is not None: val += 7 if pb < 2 else (4 if pb < 4 else 1)
    if peg is not None: val += 5 if peg < 1 else (3 if peg < 2 else 0)
    breakdown["valuation"] = min(val, 20)

    stab = 0
    de = metrics.get("de")
    ic = metrics.get("interest_coverage")
    cr = metrics.get("current_ratio")
    if de is not None: stab += 7 if de < 0.5 else (5 if de < 1 else 2)
    if ic is not None: stab += 7 if ic >= 5 else (4 if ic >= 2 else 1)
    if cr is not None: stab += 6 if cr >= 2 else (3 if cr >= 1 else 0)
    breakdown["stability"] = min(stab, 20)

    cf = 0
    ocf = metrics.get("operating_cash_flow")
    fcf = metrics.get("free_cash_flow")
    if ocf is not None and ocf > 0: cf += 5
    if fcf is not None and fcf > 0: cf += 5
    breakdown["cash_flow"] = min(cf, 10)

    total = sum(breakdown.values())

    if total >= 80: classification = "Strong Fundamentals"
    elif total >= 60: classification = "Good Fundamentals"
    elif total >= 40: classification = "Average Fundamentals"
    else: classification = "Weak Fundamentals"

    return total, classification, breakdown

def combined_decision(tech_score, fund_score):
    tech_strong = tech_score >= 50
    fund_strong = fund_score >= 60

    if tech_strong and fund_strong:
        return "HIGH CONVICTION BUY", "Both technical momentum and business fundamentals are aligned strongly."
    elif tech_strong and not fund_strong:
        return "SHORT TERM TRADE", "Strong price momentum but weak fundamentals — suitable for short-term traders only."
    elif not tech_strong and fund_strong:
        return "LONG TERM WATCHLIST", "Strong business but price momentum is weak — wait for a better entry point."
    else:
        return "AVOID", "Both technicals and fundamentals are weak — no clear reason to enter now."

def format_crore(val):
    try:
        v = float(val)
        if abs(v) >= 1e7: return f"₹{v/1e7:.1f}Cr"
        elif abs(v) >= 1e5: return f"₹{v/1e5:.1f}L"
        return f"₹{v:.0f}"
    except Exception:
        return "N/A"

def format_smart(val, prefix="", suffix="", decimals=2):
    if val is None: return "N/A"
    try:
        v = float(val)
        return f"{prefix}{v:.{decimals}f}{suffix}"
    except Exception:
        return "N/A"

def generate_smart_summary(name, tech_score, fund_score, final_decision, metrics, trend_data):
    parts = []
    npm = metrics.get("npm")
    roe = metrics.get("roe")
    if npm and npm > 10 and roe and roe > 12:
        parts.append(f"{name} demonstrates solid business quality with a healthy profit margin of {npm:.1f}% and strong return on equity of {roe:.1f}%, indicating efficient capital utilization.")
    elif npm and npm > 0:
        parts.append(f"{name} is a profitable business with a net profit margin of {npm:.1f}%, though there is room for improvement in capital efficiency.")
    else:
        parts.append(f"{name} is currently facing profitability challenges based on available financial data.")

    pe = metrics.get("pe")
    if pe and pe < 20:
        parts.append(f"At a PE ratio of {pe:.1f}x, the stock appears reasonably to attractively valued relative to its earnings.")
    elif pe and pe > 35:
        parts.append(f"The stock trades at a premium PE of {pe:.1f}x, pricing in significant future growth expectations.")
    elif pe:
        parts.append(f"The stock trades at {pe:.1f}x earnings, which is within a fair value range for its sector.")

    if tech_score >= 60:
        parts.append("Technically, the stock shows strong momentum with price action and volume confirming bullish intent from market participants.")
    elif tech_score >= 40:
        parts.append("Technically, the stock is in a consolidation phase — neither strongly bullish nor bearish in recent sessions.")
    else:
        parts.append("From a technical standpoint, the stock is currently under pressure with weak momentum signals.")

    de = metrics.get("de")
    if de and de > 1.5:
        parts.append(f"Investors should note the elevated debt-to-equity ratio of {de:.2f}x, which adds financial risk if earnings decline.")
    elif de and de < 0.5:
        parts.append("The company carries minimal debt, making it financially resilient even during economic downturns.")

    verdict_map = {
        "HIGH CONVICTION BUY": "Overall, this is a high-conviction opportunity with strong alignment across both fundamental quality and market momentum.",
        "SHORT TERM TRADE": "Overall, this is suitable for short-term traders looking to ride the momentum — long-term investors should wait for better fundamental support.",
        "LONG TERM WATCHLIST": "Overall, this is a quality business worth watching — patient long-term investors may find value if the price dips to a stronger support zone.",
        "AVOID": "Overall, the current data does not present a compelling risk-reward setup — it is prudent to stay on the sidelines until clearer signals emerge."
    }
    parts.append(verdict_map.get(final_decision, "Overall, exercise caution and conduct further research before investing."))

    return " ".join(parts)

def fetch_fundamentals(ticker):
    stock = yf.Ticker(ticker)

    try: info = stock.info
    except Exception: info = {}

    try:
        income = stock.financials
        income_q = stock.quarterly_financials
    except Exception:
        income = pd.DataFrame()
        income_q = pd.DataFrame()

    try: balance = stock.balance_sheet
    except Exception: balance = pd.DataFrame()

    try: cashflow = stock.cashflow
    except Exception: cashflow = pd.DataFrame()

    result = {}
    metrics = {}

    revenues, net_profits, years_list = [], [], []

    if not income.empty:
        for col in income.columns[:4]:
            try:
                rev = safe_val(income.loc["Total Revenue", col]) if "Total Revenue" in income.index else None
                np_val = safe_val(income.loc["Net Income", col]) if "Net Income" in income.index else None
                revenues.append(rev)
                net_profits.append(np_val)
                years_list.append(str(col.year) if hasattr(col, 'year') else str(col)[:4])
            except Exception:
                pass

    revenues = revenues[::-1]
    net_profits = net_profits[::-1]
    years_list = years_list[::-1]

    try: ebitda = safe_val(info.get("ebitda"))
    except Exception: ebitda = None

    ebitda_margin = None
    try:
        rev_ttm = safe_val(info.get("totalRevenue"))
        if ebitda and rev_ttm and rev_ttm > 0:
            ebitda_margin = round(ebitda / rev_ttm * 100, 2)
    except Exception:
        pass

    rev_trend = get_yoy_trend(revenues)
    profit_trend = get_yoy_trend(net_profits)

    result["financial_performance"] = {
        "years": years_list,
        "revenues": revenues,
        "net_profits": net_profits,
        "ebitda": ebitda,
        "ebitda_margin": ebitda_margin,
        "revenue_trend": rev_trend,
        "profit_trend": profit_trend,
        "revenues_fmt": [format_crore(r) for r in revenues],
        "profits_fmt": [format_crore(p) for p in net_profits],
        "ebitda_fmt": format_crore(ebitda) if ebitda else "N/A",
        "ebitda_margin_fmt": f"{ebitda_margin:.1f}%" if ebitda_margin else "N/A"
    }

    roe = safe_val(info.get("returnOnEquity", 0))
    if roe: roe = round(roe * 100, 2)

    roce = None
    try:
        ebit = safe_val(income.loc["EBIT", income.columns[0]]) if not income.empty and "EBIT" in income.index else None
        if ebit is None:
            ebit = safe_val(info.get("operatingIncome")) or safe_val(info.get("ebit"))
        total_assets = safe_val(info.get("totalAssets"))
        current_liab = safe_val(info.get("totalCurrentLiabilities"))
        if ebit and total_assets and current_liab:
            capital_employed = total_assets - current_liab
            if capital_employed > 0:
                roce = round(ebit / capital_employed * 100, 2)
    except Exception:
        roce = None

    npm = safe_val(info.get("profitMargins"))
    if npm: npm = round(npm * 100, 2)

    roe_status, roe_color = evaluate_metric("roe", roe)
    roce_status, roce_color = evaluate_metric("roce", roce)
    npm_status, npm_color = evaluate_metric("npm", npm)

    metrics.update({"roe": roe, "roce": roce, "npm": npm})

    result["profitability"] = {
        "roe": roe, "roe_fmt": format_smart(roe, suffix="%"), "roe_status": roe_status, "roe_color": roe_color,
        "roce": roce, "roce_fmt": format_smart(roce, suffix="%"), "roce_status": roce_status, "roce_color": roce_color,
        "npm": npm, "npm_fmt": format_smart(npm, suffix="%"), "npm_status": npm_status, "npm_color": npm_color,
        "info": {
            "roe": METRIC_INFO["roe"],
            "roce": METRIC_INFO["roce"],
            "npm": METRIC_INFO["npm"]
        }
    }

    pe = safe_val(info.get("trailingPE"))
    forward_pe = safe_val(info.get("forwardPE"))
    pb = safe_val(info.get("priceToBook"))
    peg = safe_val(info.get("pegRatio"))

    pe_status, pe_color = evaluate_metric("pe", pe)
    pb_status, pb_color = evaluate_metric("pb", pb)

    metrics.update({"pe": pe, "pb": pb, "peg": peg})

    result["valuation"] = {
        "pe": pe, "pe_fmt": format_smart(pe, suffix="x"),
        "forward_pe": forward_pe, "forward_pe_fmt": format_smart(forward_pe, suffix="x"),
        "pb": pb, "pb_fmt": format_smart(pb, suffix="x"),
        "peg": peg, "peg_fmt": format_smart(peg),
        "pe_status": pe_status, "pe_color": pe_color,
        "pb_status": pb_status, "pb_color": pb_color,
        "info": {
            "pe": METRIC_INFO["pe"],
            "pb": METRIC_INFO["pb"],
            "peg": METRIC_INFO["peg"]
        }
    }

    de = safe_val(info.get("debtToEquity"))
    if de: de = de / 100
    current_ratio = safe_val(info.get("currentRatio"))
    interest_coverage = None

    try:
        if not income.empty:
            ebit_val = safe_val(income.loc["EBIT", income.columns[0]]) if "EBIT" in income.index else None
            if ebit_val is None:
                ebit_val = safe_val(info.get("ebit"))
            interest_exp = safe_val(info.get("interestExpense"))
            if ebit_val and interest_exp and interest_exp != 0:
                interest_coverage = round(abs(ebit_val / interest_exp), 2)
    except Exception:
        pass

    de_status, de_color = evaluate_metric("de", de)
    cr_status, cr_color = evaluate_metric("current_ratio", current_ratio)
    ic_status, ic_color = evaluate_metric("interest_cov", interest_coverage)

    metrics.update({"de": de, "current_ratio": current_ratio, "interest_coverage": interest_coverage})

    result["balance_sheet"] = {
        "de": de, "de_fmt": format_smart(de, suffix="x"), "de_status": de_status, "de_color": de_color,
        "current_ratio": current_ratio, "current_ratio_fmt": format_smart(current_ratio, suffix="x"),
        "current_ratio_status": cr_status, "current_ratio_color": cr_color,
        "interest_coverage": interest_coverage, "interest_coverage_fmt": format_smart(interest_coverage, suffix="x"),
        "interest_coverage_status": ic_status, "interest_coverage_color": ic_color,
        "info": {
            "de": METRIC_INFO["de"],
            "interest_coverage": METRIC_INFO["interest_coverage"],
            "current_ratio": METRIC_INFO["current_ratio"]
        }
    }

    ocf = None
    fcf = None
    try:
        if not cashflow.empty:
            ocf_key = next((k for k in cashflow.index if "Operating" in str(k) and "Cash" in str(k)), None)
            if ocf_key:
                ocf = safe_val(cashflow.loc[ocf_key, cashflow.columns[0]])
            capex_key = next((k for k in cashflow.index if "Capital" in str(k) or "Capex" in str(k) or "Purchase" in str(k)), None)
            if capex_key:
                capex = safe_val(cashflow.loc[capex_key, cashflow.columns[0]])
                if ocf and capex:
                    fcf = round(ocf - abs(capex), 2)
    except Exception:
        pass

    if ocf is None: ocf = safe_val(info.get("operatingCashflow"))
    if fcf is None: fcf = safe_val(info.get("freeCashflow"))

    cf_trend = "Healthy" if (ocf and ocf > 0 and fcf and fcf > 0) else ("Cash Stressed" if (ocf and ocf < 0) else "Moderate")

    metrics.update({"operating_cash_flow": ocf, "free_cash_flow": fcf})

    result["cash_flow"] = {
        "operating_cash_flow": ocf, "ocf_fmt": format_crore(ocf) if ocf else "N/A",
        "free_cash_flow": fcf, "fcf_fmt": format_crore(fcf) if fcf else "N/A",
        "cash_flow_trend": cf_trend,
        "ocf_positive": ocf is not None and ocf > 0,
        "fcf_positive": fcf is not None and fcf > 0,
        "info": {
            "operating_cash_flow": METRIC_INFO["operating_cash_flow"],
            "free_cash_flow": METRIC_INFO["free_cash_flow"]
        }
    }

    promoter = safe_val(info.get("heldPercentInsiders"))
    fii = safe_val(info.get("heldPercentInstitutions"))
    if promoter: promoter = round(promoter * 100, 2)
    if fii: fii = round(fii * 100, 2)
    retail = None
    if promoter is not None and fii is not None:
        retail = round(max(0, 100 - promoter - fii), 2)

    result["shareholding"] = {
        "promoter": promoter, "promoter_fmt": format_smart(promoter, suffix="%"),
        "fii": fii, "fii_fmt": format_smart(fii, suffix="%"),
        "retail": retail, "retail_fmt": format_smart(retail, suffix="%"),
        "info": {
            "promoter_holding": METRIC_INFO["promoter_holding"],
            "fii_holding": METRIC_INFO["fii_holding"]
        }
    }

    rev_cagr = None
    profit_cagr = None

    clean_revenues = [r for r in revenues if r is not None and r > 0]
    clean_profits = [p for p in net_profits if p is not None and p > 0]

    if len(clean_revenues) >= 2:
        years_span = len(clean_revenues) - 1
        rev_cagr = compute_cagr(clean_revenues[0], clean_revenues[-1], years_span)

    if len(clean_profits) >= 2:
        years_span = len(clean_profits) - 1
        profit_cagr = compute_cagr(clean_profits[0], clean_profits[-1], years_span)

    def classify_cagr(val):
        if val is None: return "Insufficient Data", "gray"
        if val >= 15: return "High Growth", "green"
        elif val >= 8: return "Moderate Growth", "yellow"
        else: return "Low Growth", "red"

    rev_cagr_label, rev_cagr_color = classify_cagr(rev_cagr)
    profit_cagr_label, profit_cagr_color = classify_cagr(profit_cagr)

    metrics.update({"revenue_cagr": rev_cagr, "profit_cagr": profit_cagr})

    result["growth"] = {
        "revenue_cagr": rev_cagr, "revenue_cagr_fmt": format_smart(rev_cagr, suffix="%"),
        "profit_cagr": profit_cagr, "profit_cagr_fmt": format_smart(profit_cagr, suffix="%"),
        "revenue_cagr_label": rev_cagr_label, "revenue_cagr_color": rev_cagr_color,
        "profit_cagr_label": profit_cagr_label, "profit_cagr_color": profit_cagr_color,
        "info": {
            "revenue_cagr": METRIC_INFO["revenue_cagr"],
            "profit_cagr": METRIC_INFO["profit_cagr"]
        }
    }

    fund_score, fund_classification, fund_breakdown = compute_fundamental_score(metrics)
    result["fundamental_score"] = fund_score
    result["fundamental_classification"] = fund_classification
    result["fundamental_breakdown"] = fund_breakdown
    result["metrics"] = metrics

    return result, fund_score

# ──────────────────────────────────────────────
# API ROUTES
# ──────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    ticker = data.get("ticker", "").strip().upper()

    if not ticker:
        return jsonify({"error": "Please provide a stock ticker symbol."}), 400

    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period="60d")
        hist = hist.dropna(subset=["Close", "Volume"])  # <-- FIX: Added dropna to handle missing Indian data

        if hist.empty or len(hist) < 21:
            return jsonify({"error": f"No data found for '{ticker}'. Check the ticker symbol."}), 404

        close_prices = hist["Close"]
        volumes = hist["Volume"]
        current_price = round(float(close_prices.iloc[-1]), 2)

        rsi = calculate_rsi(close_prices)
        sma = calculate_sma(close_prices, period=20)
        volume_spike, volume_ratio = detect_volume_spike(volumes)
        uptrend, slope = detect_uptrend(close_prices, days=5)

        score, decision, reasoning = compute_score(
            rsi, current_price, sma, volume_spike, uptrend
        )

        chart_data = {
            "labels": [d.strftime("%b %d") for d in hist.index[-30:]],
            "prices": [round(float(p), 2) for p in close_prices.iloc[-30:]]
        }

        try:
            company_name = stock.info.get("longName", ticker)
        except Exception:
            company_name = ticker

        return jsonify({
            "ticker": ticker,
            "company_name": company_name,
            "current_price": current_price,
            "rsi": rsi,
            "sma_20": round(sma, 2),
            "volume_spike": volume_spike,
            "volume_ratio": round(volume_ratio, 2),
            "uptrend": uptrend,
            "score": score,
            "decision": decision,
            "reasoning": reasoning,
            "chart_data": chart_data,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    except Exception as e:
        return jsonify({"error": f"Analysis failed: {str(e)}"}), 500

@app.route("/scan-pro", methods=["GET"])
def scan_pro():
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        futures = {executor.submit(scan_single_stock, ticker): ticker for ticker in NSE_UNIVERSE}
        for future in concurrent.futures.as_completed(futures, timeout=90):
            result = future.result()
            if result is not None:
                results.append(result)

    if not results:
        return jsonify({"error": "No qualifying stocks found. Try again shortly.", "stocks": []}), 200

    results.sort(key=lambda x: x["score"], reverse=True)
    top_stocks = results[:10]

    best_trade = top_stocks[0] if top_stocks else None
    if best_trade:
        best_trade["is_best_trade"] = True

    return jsonify({
        "stocks": top_stocks,
        "best_trade": best_trade,
        "total_scanned": len(NSE_UNIVERSE),
        "qualified": len(results),
        "scan_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

@app.route("/analyze-stock-pro")
def analyze_stock_pro():
    ticker = request.args.get("ticker", "").strip().upper()
    if not ticker:
        return jsonify({"error": "Please provide a ticker parameter."}), 400

    try:
        stock_obj = yf.Ticker(ticker)
        hist = stock_obj.history(period="60d")
        hist = hist.dropna(subset=["Close", "Volume"])  # <-- FIX: Added dropna to handle missing Indian data

        if hist.empty or len(hist) < 21:
            return jsonify({"error": f"No market data found for '{ticker}'."}), 404

        close_prices = hist["Close"]
        volumes = hist["Volume"]
        current_price = round(float(close_prices.iloc[-1]), 2)

        rsi_val = calculate_rsi(close_prices)
        sma_val = calculate_sma(close_prices, period=20)
        volume_spike, volume_ratio = detect_volume_spike(volumes)
        uptrend, slope = detect_uptrend(close_prices, days=5)
        tech_score, tech_decision, tech_reasoning = compute_score(rsi_val, current_price, sma_val, volume_spike, uptrend)

        fund_data, fund_score = fetch_fundamentals(ticker)
        final_decision, decision_reason = combined_decision(tech_score, fund_score)

        try:
            company_name = stock_obj.info.get("longName", ticker)
        except Exception:
            company_name = ticker

        summary = generate_smart_summary(
            company_name, tech_score, fund_score, final_decision,
            fund_data.get("metrics", {}), {}
        )

        return jsonify({
            "ticker": ticker,
            "company_name": company_name,
            "price": current_price,
            "technical_score": tech_score,
            "technical_decision": tech_decision,
            "technical_reasoning": tech_reasoning,
            "fundamental_score": fund_score,
            "fundamental_classification": fund_data["fundamental_classification"],
            "fundamental_breakdown": fund_data["fundamental_breakdown"],
            "final_decision": final_decision,
            "decision_reason": decision_reason,
            "financial_performance": fund_data["financial_performance"],
            "profitability": fund_data["profitability"],
            "valuation": fund_data["valuation"],
            "balance_sheet": fund_data["balance_sheet"],
            "cash_flow": fund_data["cash_flow"],
            "shareholding": fund_data["shareholding"],
            "growth": fund_data["growth"],
            "summary": summary,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    except Exception as e:
        return jsonify({"error": f"Analysis failed: {str(e)}"}), 500

# ──────────────────────────────────────────────
# MAIN EXECUTION
# ──────────────────────────────────────────────

if __name__ == "__main__":
    app.run(debug=True, port=5000)
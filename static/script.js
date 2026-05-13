/**
 * StockSage AI — Frontend Logic (PRO UPGRADE + V3 FUNDAMENTALS)
 * Complete Integrated Version
 */

// ── STATE ──
let priceChart = null;
let autoRefreshTimer = null;
let autoRefreshActive = false;
let lastTicker = "";
let scanAutoRefreshTimer = null;
let scanAutoRefreshActive = false;
let scanProgressInterval = null;

// ── ENTRY POINTS ──
function runAnalysis() {
  const input = document.getElementById("tickerInput");
  const ticker = input.value.trim().toUpperCase();
  if (!ticker) {
    showError("Please enter a stock ticker symbol (e.g. RELIANCE.NS or AAPL).");
    return;
  }
  lastTicker = ticker;
  fetchAnalysis(ticker);
}

function quickPick(ticker) {
  document.getElementById("tickerInput").value = ticker;
  lastTicker = ticker;
  fetchAnalysis(ticker);
}

document.addEventListener("DOMContentLoaded", () => {
  const input = document.getElementById("tickerInput");
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter") runAnalysis();
  });
});

// ── ORIGINAL API CALL ──
async function fetchAnalysis(ticker) {
  setVisible("loadingSection", true);
  setVisible("errorSection", false);
  setVisible("resultsSection", false);
  
  // Hide fundamental dashboard on new search until data arrives
  const dashboard = document.getElementById("fundamentalDashboard");
  if (dashboard) dashboard.classList.add("hidden");

  const btn = document.getElementById("analyzeBtn");
  btn.disabled = true;
  btn.querySelector(".btn-text").textContent = "Analyzing";

  try {
    const response = await fetch("/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ticker })
    });

    const data = await response.json();

    if (!response.ok || data.error) {
      showError(data.error || "Failed to fetch data. Check ticker and try again.");
      return;
    }

    populateResults(data);
    setVisible("loadingSection", false);
    setVisible("resultsSection", true);

  } catch (err) {
    showError("Network error — make sure the Flask server is running on port 5000.");
  } finally {
    btn.disabled = false;
    btn.querySelector(".btn-text").textContent = "Analyze";
    setVisible("loadingSection", false);
  }
}

// ── POPULATE UI ──
function populateResults(d) {
  setText("companyName", d.company_name || d.ticker);
  setText("tickerLabel", d.ticker);
  setText("currentPrice", formatPrice(d.current_price));
  setText("lastUpdated", d.timestamp);

  const badge = document.getElementById("decisionBadge");
  badge.textContent = d.decision;
  badge.className = "decision-badge " + decisionClass(d.decision);

  const pct = Math.max(0, Math.min(100, ((d.score + 30) / 90) * 100));
  const scoreBar = document.getElementById("scoreBar");
  scoreBar.style.width = pct + "%";
  scoreBar.style.background = scoreBarColor(d.decision);
  setText("scoreValue", d.score);

  const rsiVal = d.rsi;
  setText("rsiValue", rsiVal);
  const rsiStatus = document.getElementById("rsiStatus");
  if (rsiVal < 30) {
    rsiStatus.textContent = "Oversold";
    rsiStatus.className = "ind-status bull";
  } else if (rsiVal > 70) {
    rsiStatus.textContent = "Overbought";
    rsiStatus.className = "ind-status bear";
  } else {
    rsiStatus.textContent = "Neutral";
    rsiStatus.className = "ind-status neutral";
  }

  setText("smaValue", formatPriceRaw(d.sma_20));
  const smaStatus = document.getElementById("smaStatus");
  const priceAboveSMA = d.current_price > d.sma_20;
  smaStatus.textContent = priceAboveSMA ? "Price Above" : "Price Below";
  smaStatus.className = "ind-status " + (priceAboveSMA ? "bull" : "bear");

  setText("volumeValue", d.volume_ratio + "×");
  const volStatus = document.getElementById("volumeStatus");
  volStatus.textContent = d.volume_spike ? "Spike!" : "Normal";
  volStatus.className = "ind-status " + (d.volume_spike ? "bull" : "neutral");

  setText("trendValue", d.uptrend ? "↑ Up" : "↓ Down");
  const trendStatus = document.getElementById("trendStatus");
  trendStatus.textContent = d.uptrend ? "Bullish" : "Bearish";
  trendStatus.className = "ind-status " + (d.uptrend ? "bull" : "bear");

  const list = document.getElementById("reasoningList");
  list.innerHTML = "";
  d.reasoning.forEach(reason => {
    const li = document.createElement("li");
    li.textContent = reason;
    list.appendChild(li);
  });

  renderChart(d.chart_data, d.decision);

  // V3 Integration: Fetch Fundamentals right after technicals render
  if (d.ticker) {
    fetchFundamentals(d.ticker);
  }
}

// ── CHART.JS ──
function renderChart(chartData, decision) {
  const ctx = document.getElementById("priceChart").getContext("2d");
  if (priceChart) {
    priceChart.destroy();
    priceChart = null;
  }
  const lineColor = chartLineColor(decision);
  const gradient = ctx.createLinearGradient(0, 0, 0, 220);
  gradient.addColorStop(0, lineColor + "30");
  gradient.addColorStop(1, lineColor + "00");

  priceChart = new Chart(ctx, {
    type: "line",
    data: {
      labels: chartData.labels,
      datasets: [{
        label: "Close Price",
        data: chartData.prices,
        borderColor: lineColor,
        backgroundColor: gradient,
        borderWidth: 2,
        pointRadius: 2,
        pointHoverRadius: 5,
        tension: 0.35,
        fill: true
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { intersect: false, mode: "index" },
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: "#161a22",
          borderColor: "#232836",
          borderWidth: 1,
          titleColor: "#6b7280",
          bodyColor: "#e8eaf0",
          titleFont: { family: "'IBM Plex Mono'" },
          bodyFont: { family: "'IBM Plex Mono'", size: 13 },
          padding: 10
        }
      },
      scales: {
        x: {
          ticks: { color: "#3d4455", font: { family: "'IBM Plex Mono'", size: 10 }, maxTicksLimit: 8 },
          grid: { color: "#232836" }
        },
        y: {
          ticks: {
            color: "#3d4455",
            font: { family: "'IBM Plex Mono'", size: 10 },
            callback: val => "₹" + Number(val).toLocaleString("en-IN", { minimumFractionDigits: 0 })
          },
          grid: { color: "#232836" }
        }
      }
    }
  });
}

// ── ORIGINAL AUTO-REFRESH ──
function toggleAutoRefresh() {
  const btn = document.getElementById("refreshBtn");
  const status = document.getElementById("refreshStatus");

  if (autoRefreshActive) {
    clearInterval(autoRefreshTimer);
    autoRefreshTimer = null;
    autoRefreshActive = false;
    btn.textContent = "⟳ Enable Auto-Refresh (60s)";
    btn.classList.remove("active");
    status.textContent = "";
  } else {
    if (!lastTicker) {
      showError("Run an analysis first, then enable auto-refresh.");
      return;
    }
    autoRefreshActive = true;
    btn.textContent = "⟳ Auto-Refresh ON";
    btn.classList.add("active");
    let countdown = 60;
    status.textContent = `Next refresh in ${countdown}s`;
    autoRefreshTimer = setInterval(() => {
      countdown--;
      if (countdown <= 0) {
        countdown = 60;
        fetchAnalysis(lastTicker);
      }
      status.textContent = `Next refresh in ${countdown}s`;
    }, 1000);
  }
}


// ═══════════════════════════════════════════
// PRO SCANNER LOGIC
// ═══════════════════════════════════════════

async function runProScan() {
  const btn = document.getElementById("scanBtn");
  const btnText = document.getElementById("scanBtnText");

  btn.disabled = true;
  btnText.textContent = "Scanning...";
  setVisible("scannerLoading", true);
  setVisible("scannerError", false);
  setVisible("bestTradeWrap", false);
  setVisible("topPicksGrid", false);
  setVisible("scannerEmpty", false);
  setVisible("scannerStats", false);

  startScanProgress();

  try {
    const response = await fetch("/scan-pro");
    const data = await response.json();

    stopScanProgress();

    if (!response.ok || data.error) {
      setVisible("scannerLoading", false);
      setVisible("scannerError", true);
      setText("scannerErrorMsg", data.error || "Scan failed. Try again.");
      setVisible("scannerEmpty", true);
      return;
    }

    setVisible("scannerLoading", false);

    setText("statScanned", data.total_scanned);
    setText("statQualified", data.qualified);
    setText("statShowing", Math.min(data.stocks.length, 10));
    setText("scanTimeLabel", "Last scan: " + data.scan_time);
    setVisible("scannerStats", true);

    if (data.best_trade) {
      renderBestTrade(data.best_trade);
      setVisible("bestTradeWrap", true);
    }

    if (data.stocks && data.stocks.length > 0) {
      renderTopPicks(data.stocks);
      setVisible("topPicksGrid", true);
    } else {
      setVisible("scannerEmpty", true);
    }

    startScanCountdown(75);

  } catch (err) {
    stopScanProgress();
    setVisible("scannerLoading", false);
    setVisible("scannerError", true);
    setText("scannerErrorMsg", "Network error — make sure Flask server is running.");
    setVisible("scannerEmpty", true);
  } finally {
    btn.disabled = false;
    btnText.textContent = "Re-Scan Market";
  }
}

function renderBestTrade(stock) {
  const card = document.getElementById("bestTradeCard");
  const classMap = classificationClass(stock.classification);
  const confColor = confidenceColor(stock.confidence);

  card.innerHTML = `
    <div class="bt-top">
      <div class="bt-left">
        <div class="bt-name">${escapeHtml(stock.name)}</div>
        <div class="bt-ticker">${escapeHtml(stock.stock)}</div>
        <div class="bt-price">₹${formatNum(stock.price)}</div>
      </div>
      <div class="bt-right">
        <div class="pro-badge ${classMap}">${escapeHtml(stock.classification)}</div>
        <div class="pro-score">Score: <strong>${stock.score}</strong>/100</div>
        <div class="pro-confidence" style="color:${confColor}">
          ● ${stock.confidence} Confidence
        </div>
      </div>
    </div>
    <div class="bt-reason">${escapeHtml(stock.reason)}</div>
    <div class="trade-setup-row">
      <div class="trade-box entry">
        <span class="trade-lbl">Entry</span>
        <span class="trade-val">₹${formatNum(stock.entry)}</span>
      </div>
      <div class="trade-box stoploss">
        <span class="trade-lbl">Stop Loss</span>
        <span class="trade-val">₹${formatNum(stock.stop_loss)}</span>
        <span class="trade-risk">Risk: ${stock.risk_pct}%</span>
      </div>
      <div class="trade-box target1">
        <span class="trade-lbl">Target 1</span>
        <span class="trade-val">₹${formatNum(stock.target1)}</span>
      </div>
      <div class="trade-box target2">
        <span class="trade-lbl">Target 2</span>
        <span class="trade-val">₹${formatNum(stock.target2)}</span>
      </div>
    </div>
    <div class="bt-validation">
      <span class="val-icon">◎</span> ${escapeHtml(stock.validation)}
    </div>
    <div class="bt-meta">
      <span class="meta-tag trend-tag">${escapeHtml(stock.trend)}</span>
      <span class="meta-tag mom-tag">Momentum: ${escapeHtml(stock.momentum)}</span>
      <span class="meta-tag vol-tag">Vol: ${stock.volume_ratio}×</span>
      <span class="meta-tag rsi-tag">RSI: ${stock.rsi}</span>
    </div>
  `;
}

function renderTopPicks(stocks) {
  const list = document.getElementById("picksList");
  list.innerHTML = "";

  const picks = stocks.slice(1);

  picks.forEach((stock, idx) => {
    const classMap = classificationClass(stock.classification);
    const confColor = confidenceColor(stock.confidence);
    const card = document.createElement("div");
    card.className = "pick-card";
    card.style.animationDelay = (idx * 0.06) + "s";
    card.innerHTML = `
      <div class="pick-top">
        <div class="pick-rank">#${idx + 2}</div>
        <div class="pick-info">
          <div class="pick-name">${escapeHtml(stock.name)}</div>
          <div class="pick-ticker">${escapeHtml(stock.stock)}</div>
        </div>
        <div class="pick-price">₹${formatNum(stock.price)}</div>
        <div class="pick-badge-wrap">
          <div class="pro-badge ${classMap} sm">${escapeHtml(stock.classification)}</div>
          <div class="pick-score">${stock.score}/100</div>
        </div>
      </div>
      <div class="pick-reason">${escapeHtml(stock.reason)}</div>
      <div class="pick-meta">
        <span class="meta-tag trend-tag">${escapeHtml(stock.trend)}</span>
        <span class="meta-tag">Mom: ${escapeHtml(stock.momentum)}</span>
        <span class="meta-tag">Vol: ${stock.volume_ratio}×</span>
        <span class="meta-tag">RSI: ${stock.rsi}</span>
        <span class="meta-tag" style="color:${confColor}">● ${stock.confidence}</span>
      </div>
      <div class="pick-setup">
        <span class="setup-item">📥 Entry <strong>₹${formatNum(stock.entry)}</strong></span>
        <span class="setup-item">🛡 SL <strong>₹${formatNum(stock.stop_loss)}</strong></span>
        <span class="setup-item">🎯 T1 <strong>₹${formatNum(stock.target1)}</strong></span>
        <span class="setup-item">🚀 T2 <strong>₹${formatNum(stock.target2)}</strong></span>
      </div>
      <div class="pick-validation">◎ ${escapeHtml(stock.validation)}</div>
    `;
    list.appendChild(card);
  });
}

function startScanProgress() {
  const fill = document.getElementById("scanProgressFill");
  let pct = 0;
  fill.style.width = "0%";
  scanProgressInterval = setInterval(() => {
    pct += (100 - pct) * 0.025;
    fill.style.width = Math.min(pct, 92) + "%";
  }, 500);
}

function stopScanProgress() {
  if (scanProgressInterval) {
    clearInterval(scanProgressInterval);
    scanProgressInterval = null;
  }
  const fill = document.getElementById("scanProgressFill");
  if (fill) fill.style.width = "100%";
}

function startScanCountdown(seconds) {
  const pill = document.getElementById("scanAutoRefreshPill");
  const countdown = document.getElementById("scanCountdown");
  if (pill) pill.classList.remove("hidden");

  let remaining = seconds;
  if (scanAutoRefreshTimer) clearInterval(scanAutoRefreshTimer);

  scanAutoRefreshTimer = setInterval(() => {
    remaining--;
    if (countdown) countdown.textContent = remaining + "s";
    if (remaining <= 0) {
      clearInterval(scanAutoRefreshTimer);
      runProScan(); 
    }
  }, 1000);
}

// ── HELPERS ──
function setVisible(id, visible) {
  const el = document.getElementById(id);
  if (!el) return;
  visible ? el.classList.remove("hidden") : el.classList.add("hidden");
}

function setText(id, value) {
  const el = document.getElementById(id);
  if (el) el.textContent = value;
}

function showError(message) {
  setVisible("loadingSection", false);
  setVisible("resultsSection", false);
  setVisible("errorSection", true);
  setText("errorMessage", message);
}

function formatPrice(price) {
  const ticker = lastTicker || "";
  const symbol = ticker.endsWith(".NS") || ticker.endsWith(".BO") ? "₹" : "$";
  return symbol + Number(price).toLocaleString("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  });
}

function formatPriceRaw(price) {
  const ticker = lastTicker || "";
  const symbol = ticker.endsWith(".NS") || ticker.endsWith(".BO") ? "₹" : "$";
  return symbol + Number(price).toLocaleString("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  });
}

function formatNum(n) {
  return Number(n).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

function decisionClass(decision) {
  const map = { "STRONG BUY": "strong-buy", "BUY": "buy", "HOLD": "hold", "SELL": "sell" };
  return map[decision] || "hold";
}

function classificationClass(classification) {
  const map = {
    "HIGH CONVICTION BUY": "hc-buy",
    "BUY": "buy",
    "WATCHLIST": "watchlist",
    "AVOID": "avoid"
  };
  return map[classification] || "watchlist";
}

function confidenceColor(confidence) {
  const map = { "High": "#00ffc8", "Medium": "#ffd600", "Low": "#ff4d6d" };
  return map[confidence] || "#6b7280";
}

function chartLineColor(decision) {
  const map = { "STRONG BUY": "#00ffc8", "BUY": "#00e676", "HOLD": "#ffd600", "SELL": "#ff4d6d" };
  return map[decision] || "#00d4ff";
}

function scoreBarColor(decision) {
  return chartLineColor(decision);
}

// ═══════════════════════════════════════════════════════
// V3: COMPANY INTELLIGENCE DASHBOARD (FUNDAMENTALS)
// ═══════════════════════════════════════════════════════

const METRIC_INFO = {
  revenue: {
    title: "Revenue",
    what: "Revenue is the total money a company earns from its business activities before any expenses.",
    why: "Revenue growth tells you if the business is expanding. Consistently rising revenue means growing demand for its products or services.",
    ideal: "Year-over-year growth of 10–20%+ is considered healthy for most sectors.",
    impact: "Rising revenue supports a BUY decision as it shows business expansion and market share gains."
  },
  net_profit: {
    title: "Net Profit",
    what: "Net Profit is what remains after all expenses, taxes, and interest are paid — it's the actual earnings of the company.",
    why: "Profit growth is the ultimate measure of business health. A company that grows revenue but shrinks profits is a warning sign.",
    ideal: "Consistent profit growth of 10–15%+ annually is a positive indicator.",
    impact: "Growing net profit strongly supports a BUY decision as it directly increases shareholder value."
  },
  ebitda_margin: {
    title: "EBITDA Margin",
    what: "EBITDA Margin shows how much profit a company makes from operations before interest and taxes, as a percentage of revenue.",
    why: "It removes the effects of financing and accounting decisions, giving a cleaner view of operational efficiency.",
    ideal: "Above 20% is considered strong. Below 10% may indicate thin margins or operational inefficiency.",
    impact: "High and improving EBITDA margins signal strong pricing power and cost control, which is bullish."
  },
  roe: {
    title: "Return on Equity (ROE)",
    what: "ROE measures how much profit a company generates for every rupee of shareholder money invested.",
    why: "It's a key measure of management effectiveness. High ROE means the company is using your money efficiently.",
    ideal: "Above 15% is strong. Warren Buffett looks for companies with ROE consistently above 20%.",
    impact: "High ROE supports a BUY — it means management is compounding shareholder wealth effectively."
  },
  roce: {
    title: "Return on Capital Employed (ROCE)",
    what: "ROCE measures how efficiently a company uses ALL its capital — both equity and debt — to generate profit.",
    why: "It's considered even more comprehensive than ROE as it accounts for borrowed money too.",
    ideal: "Above 18% is excellent. ROCE above the cost of capital (usually 8–12%) creates shareholder value.",
    impact: "High ROCE means the business earns more than it costs to operate — a key BUY signal."
  },
  npm: {
    title: "Net Profit Margin",
    what: "Net Profit Margin is the percentage of revenue that converts to actual profit after all costs.",
    why: "It tells you how efficiently a company runs its business. Higher margins mean more money flowing to shareholders.",
    ideal: "Varies by sector. IT companies often see 15–25%, while retail may be 2–5%. Trend matters more than absolute level.",
    impact: "Expanding margins are bullish — they signal pricing power, cost discipline, or economies of scale."
  },
  pe: {
    title: "Price-to-Earnings (PE) Ratio",
    what: "PE ratio tells you how much you're paying for every ₹1 of the company's earnings.",
    why: "It's the most widely used valuation metric. A high PE means the market expects high future growth; low PE may mean undervaluation.",
    ideal: "Below 15 is often considered cheap, 15–25 is fair, above 35 may be expensive. Compare with sector peers.",
    impact: "Low PE relative to peers or historical averages is a BUY signal — you're getting more earnings per rupee invested."
  },
  pb: {
    title: "Price-to-Book (PB) Ratio",
    what: "PB ratio compares the stock price to the company's net asset value (what it owns minus what it owes).",
    why: "Helps identify if you're paying a fair price for the company's underlying assets.",
    ideal: "Below 1 may indicate undervaluation (or distress). 1–3 is normal. Above 5 is very premium.",
    impact: "Low PB can signal a value opportunity, especially when combined with high ROE."
  },
  peg: {
    title: "PEG Ratio",
    what: "PEG Ratio is the PE ratio divided by the earnings growth rate. It adjusts valuation for the company's growth speed.",
    why: "A high PE company can still be cheap if it grows fast enough. PEG normalizes for this.",
    ideal: "Below 1 is considered undervalued for the growth rate. Above 2 may be expensive.",
    impact: "PEG below 1 is a strong BUY signal — you're paying less than the growth rate justifies."
  },
  de: {
    title: "Debt-to-Equity Ratio",
    what: "Debt-to-Equity ratio shows how much debt a company has relative to shareholder equity.",
    why: "High debt means higher financial risk — if profits fall, the company may struggle to pay interest.",
    ideal: "Below 0.5 is conservative. 0.5–1.5 is normal. Above 2 requires caution.",
    impact: "Low D/E is a BUY signal — it means the company is financially resilient with a strong balance sheet."
  },
  interest_coverage: {
    title: "Interest Coverage Ratio",
    what: "Interest Coverage Ratio shows how many times a company can pay its interest expense from operating profits.",
    why: "It measures the safety margin for debt payments. Low coverage means high default risk.",
    ideal: "Above 5x is very safe. 2–5x is acceptable. Below 2x is risky.",
    impact: "High interest coverage supports BUY — the company comfortably handles its debt obligations."
  },
  current_ratio: {
    title: "Current Ratio",
    what: "Current Ratio compares current assets to current liabilities, measuring short-term liquidity.",
    why: "It shows if a company can pay its short-term bills without selling assets or borrowing.",
    ideal: "Above 2 is strong. 1–2 is adequate. Below 1 signals potential liquidity issues.",
    impact: "High current ratio supports BUY — the company has strong financial flexibility in the short term."
  },
  operating_cash_flow: {
    title: "Operating Cash Flow",
    what: "Operating Cash Flow is the actual cash generated from the company's core business operations.",
    why: "Profits can be manipulated through accounting; cash cannot. Positive OCF means the business genuinely generates cash.",
    ideal: "Consistently positive and growing OCF is ideal. OCF should ideally exceed net profit.",
    impact: "Strong positive OCF is a key BUY indicator — it confirms that reported profits are backed by real cash."
  },
  free_cash_flow: {
    title: "Free Cash Flow",
    what: "Free Cash Flow is cash left after paying for capital expenditures — money available for dividends, buybacks, or reinvestment.",
    why: "FCF is the 'true profit' of a business. Companies with high FCF can reward shareholders generously.",
    ideal: "Positive and growing FCF is excellent. FCF yield above 4% is attractive.",
    impact: "High FCF strongly supports a BUY — it signals a cash-generating machine that can create shareholder value."
  },
  promoter_holding: {
    title: "Promoter Holding %",
    what: "Promoter Holding % is the percentage of shares owned by the company's founders or controlling shareholders.",
    why: "High promoter holding shows the founders have skin in the game and are aligned with minority shareholders.",
    ideal: "Above 50% is considered high and positive. Below 25% may raise governance concerns.",
    impact: "Rising promoter holding is a BUY signal — insiders are increasing their stake, showing confidence in the business."
  },
  fii_holding: {
    title: "Institutional Holding (FII/DII)",
    what: "FII/Institutional Holding % is the share owned by large professional investors like mutual funds, insurance companies, and foreign investors.",
    why: "Institutional investors do deep research before investing. High institutional ownership signals quality and credibility.",
    ideal: "Rising institutional ownership is positive. Sudden exits can be a warning sign.",
    impact: "High and rising institutional holding supports BUY — 'smart money' is backing this stock."
  },
  revenue_cagr: {
    title: "Revenue CAGR",
    what: "Revenue CAGR is the Compound Annual Growth Rate of revenue over multiple years — the consistent growth rate per year.",
    why: "CAGR smooths out year-to-year volatility to show the underlying growth trajectory of the business.",
    ideal: "Above 15% is high growth. 8–15% is moderate. Below 5% is slow growth.",
    impact: "High revenue CAGR supports BUY — it means the business is steadily expanding its market presence."
  },
  profit_cagr: {
    title: "Profit CAGR",
    what: "Profit CAGR is the Compound Annual Growth Rate of net profit — how fast earnings have grown per year.",
    why: "Earnings growth is the primary driver of long-term stock prices. Consistent profit CAGR creates wealth.",
    ideal: "Above 15% is excellent. 8–15% is solid. Below 5% is weak.",
    impact: "High profit CAGR is a strong BUY signal — earnings compounding at high rates creates significant shareholder value over time."
  }
};

function showInfo(metricKey) {
  const info = METRIC_INFO[metricKey];
  if (!info) return;

  const modal = document.getElementById("infoModal");
  const title = document.getElementById("infoModalTitle");
  const body = document.getElementById("infoModalBody");

  title.textContent = info.title;
  body.innerHTML = `
    <div class="fd-modal-row">
      <div class="fd-modal-row-label">What is it?</div>
      <div class="fd-modal-row-text">${info.what}</div>
    </div>
    <div class="fd-modal-row">
      <div class="fd-modal-row-label">Why it matters</div>
      <div class="fd-modal-row-text">${info.why}</div>
    </div>
    <div class="fd-modal-row">
      <div class="fd-modal-row-label">Ideal Range</div>
      <div class="fd-modal-row-text ideal">📊 ${info.ideal}</div>
    </div>
    <div class="fd-modal-row">
      <div class="fd-modal-row-label">Impact on Buy/Sell</div>
      <div class="fd-modal-row-text impact">→ ${info.impact}</div>
    </div>
  `;

  modal.classList.remove("hidden");
}

function closeInfoModal() {
  const modal = document.getElementById("infoModal");
  if(modal) modal.classList.add("hidden");
}

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") closeInfoModal();
});

function switchTab(tabName) {
  document.querySelectorAll(".fd-tab").forEach(btn => {
    btn.classList.toggle("active", btn.dataset.tab === tabName);
  });
  document.querySelectorAll(".fd-tab-content").forEach(content => {
    content.classList.toggle("hidden", content.id !== `tab-${tabName}`);
    content.classList.toggle("active", content.id === `tab-${tabName}`);
  });
}

function colorClass(color) {
  return color || "gray";
}

function trendClass(trend) {
  const map = { "Increasing": "increasing", "Declining": "declining", "Stable": "stable" };
  return map[trend] || "stable";
}

function finalBadgeClass(decision) {
  const map = {
    "HIGH CONVICTION BUY": "hc-buy",
    "SHORT TERM TRADE": "short-trade",
    "LONG TERM WATCHLIST": "lt-watch",
    "AVOID": "avoid"
  };
  return map[decision] || "avoid";
}

function scoreBarColorByPct(pct) {
  if (pct >= 70) return "var(--accent-teal)";
  if (pct >= 50) return "var(--accent-yellow)";
  return "var(--accent-red)";
}

async function fetchFundamentals(ticker) {
  const dashboard = document.getElementById("fundamentalDashboard");
  if(dashboard) dashboard.classList.remove("hidden");

  const fdSummary = document.getElementById("fdSummary");
  const fdCompanyName = document.getElementById("fdCompanyName");
  
  if(fdSummary) fdSummary.textContent = "Fetching fundamental data — this may take a few seconds...";
  if(fdCompanyName) fdCompanyName.textContent = "Loading...";

  try {
    const response = await fetch(`/analyze-stock-pro?ticker=${encodeURIComponent(ticker)}`);
    const data = await response.json();

    if (!response.ok || data.error) {
      if(fdSummary) fdSummary.textContent = data.error || "Failed to load fundamental data.";
      return;
    }

    populateFundamentals(data);

  } catch (err) {
    if(fdSummary) fdSummary.textContent = "Could not load fundamental data — make sure Flask server is running.";
  }
}

function populateFundamentals(d) {
  setText("fdCompanyName", d.company_name || d.ticker);
  setText("fdTicker", d.ticker);
  setText("fdPrice", "₹" + Number(d.price).toLocaleString("en-IN", { minimumFractionDigits: 2 }));
  setText("fdTimestamp", d.timestamp);

  const techScoreEl = document.getElementById("fdTechScore");
  if(techScoreEl) {
    techScoreEl.textContent = d.technical_score;
    techScoreEl.style.color = d.technical_score >= 50 ? "var(--accent-teal)" : "var(--accent-red)";
  }

  setText("fdTechDecision", d.technical_decision || "");
  setText("fdFundScore", d.fundamental_score);
  setText("fdFundClass", d.fundamental_classification || "");

  const finalBadge = document.getElementById("fdFinalBadge");
  if(finalBadge) {
    finalBadge.textContent = d.final_decision;
    finalBadge.className = "fd-final-badge " + finalBadgeClass(d.final_decision);
  }
  setText("fdFinalReason", d.decision_reason || "");

  setText("fdSummary", d.summary || "—");

  const bars = document.getElementById("fdScoreBars");
  const maxMap = { profitability: 25, growth: 25, valuation: 20, stability: 20, cash_flow: 10 };
  if(bars) {
    bars.innerHTML = "";
    if (d.fundamental_breakdown) {
      Object.entries(d.fundamental_breakdown).forEach(([key, val]) => {
        const max = maxMap[key] || 25;
        const pct = (val / max) * 100;
        const color = scoreBarColorByPct(pct);
        const label = key.replace("_", " ").replace(/\b\w/g, c => c.toUpperCase());
        bars.innerHTML += `
          <div class="fd-score-bar-row">
            <div class="fd-sbar-label">${label}</div>
            <div class="fd-sbar-track">
              <div class="fd-sbar-fill" style="width:${pct}%;background:${color}"></div>
            </div>
            <div class="fd-sbar-val">${val}/${max}</div>
          </div>
        `;
      });
    }
  }

  const g = d.growth || {};
  setMetricDisplay("fdRevCAGR", "fdRevCAGRLabel", g.revenue_cagr_fmt, g.revenue_cagr_label, g.revenue_cagr_color);
  setMetricDisplay("fdProfitCAGR", "fdProfitCAGRLabel", g.profit_cagr_fmt, g.profit_cagr_label, g.profit_cagr_color);

  const prof = d.profitability || {};
  setMetricDisplay("ovNPM", "ovNPMStatus", prof.npm_fmt, prof.npm_status, prof.npm_color);
  setMetricDisplay("ovROE", "ovROEStatus", prof.roe_fmt, prof.roe_status, prof.roe_color);

  const val = d.valuation || {};
  setMetricDisplay("ovPE", "ovPEStatus", val.pe_fmt, val.pe_status, val.pe_color);
  setMetricDisplay("ovPB", "ovPBStatus", val.pb_fmt, val.pb_status, val.pb_color);

  const cf = d.cash_flow || {};
  setMetricDisplay("ovOCF", "ovOCFStatus",
    cf.ocf_fmt,
    cf.ocf_positive ? "Positive" : "Negative",
    cf.ocf_positive ? "green" : "red"
  );
  setMetricDisplay("ovFCF", "ovFCFStatus",
    cf.fcf_fmt,
    cf.fcf_positive ? "Positive" : "Negative",
    cf.fcf_positive ? "green" : "red"
  );

  const fp = d.financial_performance || {};
  renderRevenueTable(fp);
  setText("fdEBITDA", fp.ebitda_fmt || "N/A");
  setText("fdEBITDAMargin", fp.ebitda_margin_fmt || "N/A");

  const revTrendEl = document.getElementById("fdRevTrend");
  const profTrendEl = document.getElementById("fdProfTrend");
  if (revTrendEl) { revTrendEl.textContent = fp.revenue_trend || "—"; revTrendEl.className = "fd-trend-val " + trendClass(fp.revenue_trend); }
  if (profTrendEl) { profTrendEl.textContent = fp.profit_trend || "—"; profTrendEl.className = "fd-trend-val " + trendClass(fp.profit_trend); }

  setRatioCard("ratioROE", "ratioROEStatus", "ratioROEInterp", prof.roe_fmt, prof.roe_status, prof.roe_color,
    prof.roe ? `This company earns ${prof.roe_fmt} profit for every ₹100 of equity invested by shareholders.` : "Data unavailable.");
  setRatioCard("ratioROCE", "ratioROCEStatus", "ratioROCEInterp", prof.roce_fmt, prof.roce_status, prof.roce_color,
    prof.roce ? `Every ₹100 of capital employed generates ${prof.roce_fmt} in operating profit.` : "Data unavailable.");
  setRatioCard("ratioNPM", "ratioNPMStatus", "ratioNPMInterp", prof.npm_fmt, prof.npm_status, prof.npm_color,
    prof.npm ? `For every ₹100 in revenue, the company keeps ${prof.npm_fmt} as net profit after all expenses.` : "Data unavailable.");

  setRatioCard("valPE", "valPEStatus", "valPEInterp", val.pe_fmt, val.pe_status, val.pe_color,
    val.pe ? `Investors are paying ${val.pe_fmt} for each rupee of annual earnings — the market's growth expectation is priced in.` : "Data unavailable.");
  setRatioCard("valPB", "valPBStatus", "valPBInterp", val.pb_fmt, val.pb_status, val.pb_color,
    val.pb ? `The stock trades at ${val.pb_fmt} times its book value (net assets). Anything above 1x means the market sees future earning potential.` : "Data unavailable.");

  const pegStatus = val.peg ? (val.peg < 1 ? "Undervalued" : (val.peg < 2 ? "Fair" : "Expensive")) : "N/A";
  const pegColor = val.peg ? (val.peg < 1 ? "green" : (val.peg < 2 ? "yellow" : "red")) : "gray";
  setRatioCard("valPEG", "valPEGStatus", "valPEGInterp", val.peg_fmt, pegStatus, pegColor,
    val.peg ? `PEG of ${val.peg_fmt} means the valuation is ${pegStatus.toLowerCase()} relative to the company's growth rate.` : "Data unavailable.");

  setText("valForwardPE", val.forward_pe_fmt || "N/A");

  const bs = d.balance_sheet || {};
  setRatioCard("balDE", "balDEStatus", "balDEInterp", bs.de_fmt, bs.de_status, bs.de_color,
    bs.de !== null ? `For every ₹1 of equity, the company carries ${bs.de_fmt} in debt. ${bs.de_status === "Low Risk" ? "This is comfortably low." : bs.de_status === "High Risk" ? "This is elevated — monitor closely." : "This is within acceptable limits."}` : "Data unavailable.");
  setRatioCard("balIC", "balICStatus", "balICInterp", bs.interest_coverage_fmt, bs.interest_coverage_status, bs.interest_coverage_color,
    bs.interest_coverage ? `The company can cover its interest payments ${bs.interest_coverage_fmt} times from operating profits. ${bs.interest_coverage_status === "Strong" ? "This is very safe." : "Monitor debt servicing capacity."}` : "Data unavailable.");
  setRatioCard("balCR", "balCRStatus", "balCRInterp", bs.current_ratio_fmt, bs.current_ratio_status, bs.current_ratio_color,
    bs.current_ratio ? `For every ₹1 of short-term liabilities, the company has ${bs.current_ratio_fmt} in current assets. ${bs.current_ratio_status === "Strong" ? "Excellent short-term liquidity." : "Adequate but watch for cash flow issues."}` : "Data unavailable.");

  setBigMetric("balOCF", "balOCFStatus", cf.ocf_fmt, cf.ocf_positive ? "Positive" : "Negative", cf.ocf_positive ? "green" : "red");
  setBigMetric("balFCF", "balFCFStatus", cf.fcf_fmt, cf.fcf_positive ? "Positive" : "Negative", cf.fcf_positive ? "green" : "red");

  const sh = d.shareholding || {};
  setText("shPromoter", sh.promoter_fmt || "N/A");
  setText("shFII", sh.fii_fmt || "N/A");
  setText("shRetail", sh.retail_fmt || "N/A");

  const holdingBars = document.getElementById("fdHoldingBars");
  if(holdingBars) {
    holdingBars.innerHTML = "";
    const holdings = [
      { label: "Promoters", val: sh.promoter, fmt: sh.promoter_fmt, cls: "promoter" },
      { label: "Institutions (FII/DII)", val: sh.fii, fmt: sh.fii_fmt, cls: "fii" },
      { label: "Retail Public", val: sh.retail, fmt: sh.retail_fmt, cls: "retail" }
    ];
    holdings.forEach(h => {
      const pct = h.val !== null ? Math.min(h.val, 100) : 0;
      holdingBars.innerHTML += `
        <div class="fd-holding-row">
          <div class="fd-holding-label">${h.label}</div>
          <div class="fd-holding-track">
            <div class="fd-holding-fill ${h.cls}" style="width:${pct}%"></div>
          </div>
          <div class="fd-holding-val">${h.fmt || "N/A"}</div>
        </div>
      `;
    });
  }

  switchTab("overview");
}

function setMetricDisplay(valId, badgeId, valText, badgeText, color) {
  const valEl = document.getElementById(valId);
  const badgeEl = document.getElementById(badgeId);
  if (valEl) valEl.textContent = valText || "N/A";
  if (badgeEl) {
    badgeEl.textContent = badgeText || "—";
    badgeEl.className = "fd-metric-badge " + colorClass(color);
  }
}

function setRatioCard(valId, statusId, interpId, valText, status, color, interp) {
  const valEl = document.getElementById(valId);
  const statusEl = document.getElementById(statusId);
  const interpEl = document.getElementById(interpId);
  if (valEl) valEl.textContent = valText || "N/A";
  if (statusEl) { statusEl.textContent = status || "—"; statusEl.className = "fd-metric-badge-lg " + colorClass(color); }
  if (interpEl) interpEl.textContent = interp || "—";
}

function setBigMetric(valId, statusId, valText, status, color) {
  const valEl = document.getElementById(valId);
  const statusEl = document.getElementById(statusId);
  if (valEl) valEl.textContent = valText || "N/A";
  if (statusEl) { statusEl.textContent = status || "—"; statusEl.className = "fd-metric-badge-lg " + colorClass(color); }
}

function renderRevenueTable(fp) {
  const container = document.getElementById("fdRevenueTable");
  if (!container) return;
  if (!fp.years || !fp.years.length) {
    container.innerHTML = '<p style="color:var(--text-muted);font-size:0.82rem;padding:12px">Financial history not available.</p>';
    return;
  }

  let headerRow = "<tr><th>Metric</th>" + fp.years.map(y => `<th>${y}</th>`).join("") + "</tr>";
  let revRow = "<tr><td>Revenue</td>" + fp.revenues_fmt.map(v => `<td>${v || "N/A"}</td>`).join("") + "</tr>";
  let profRow = "<tr><td>Net Profit</td>" + fp.profits_fmt.map(v => `<td>${v || "N/A"}</td>`).join("") + "</tr>";

  container.innerHTML = `<table class="fd-rev-table">${headerRow}${revRow}${profRow}</table>`;
}
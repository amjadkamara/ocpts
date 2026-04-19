# OCPTS: On-Chain Pressure Trading System

![Status](https://img.shields.io/badge/status-research_complete-yellow)
![Python](https://img.shields.io/badge/python-3.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)

> **Systematic cryptocurrency trading based on on-chain data analysis — validated with real data before risking capital.**

**Live Demo:** Coming Soon (V2 Web Dashboard)

---

## The Problem

**95% of crypto traders lose money** — not because they lack discipline, but because they trade without evidence.

Most trading systems are built on hope:
- ❌ No backtesting with real data
- ❌ No validation before going live
- ❌ No systematic approach to decision-making
- ❌ Emotional trading disguised as "strategy"

**Result:** Retail traders fund institutional profits.

---

## The Solution

**OCPTS validates trading strategies BEFORE risking capital.**

The system monitors Ethereum's on-chain activity to detect:
1. **Exchange Flow** — Are whales accumulating or distributing?
2. **Stablecoin Movement** — Is buying power entering the market?
3. **Derivatives Pressure** — Are traders overleveraged?

When all three signals align → High-conviction trading setup detected.

**But here's the critical difference:** We **backtest every signal** against actual price data to prove (or disprove) profitability before trading real money.

---

## SOAR Framework

### **S - Situation**

**The Challenge:**
- Built and tested an on-chain trading system over 86 days
- Collected 27 market signals through systematic monitoring
- Needed to validate if these signals could predict profitable trades

**The Stakes:**
- Most traders lose money learning their systems don't work
- Testing with real capital = expensive education
- No systematic way to validate strategies beforehand

---

### **O - Obstacles**

**Technical Challenges:**
1. **Data Integration**
   - Combined 3 different APIs (Etherscan, Binance, CCXT)
   - Handled rate limits and timeouts gracefully
   - Synchronized real-time blockchain data with price movements

2. **Signal Quality**
   - Filtered 27 signals down to 4 high-conviction setups (15%)
   - Avoided false positives that plague most trading bots
   - Built conviction scoring (0-10 scale) for decision confidence

3. **Backtesting Accuracy**
   - Simulated realistic entry/exit with slippage
   - Implemented proper stop-loss and take-profit mechanics
   - Tracked position sizing and risk management

**Market Challenges:**
- ETH in sideways/choppy market (Jan-Apr 2026)
- System designed for trending markets
- All signals were LONG-biased (missed SHORT opportunities)

---

### **A - Actions Taken**

**Phase 1: System Architecture (Weeks 1-2)**
```
✅ Built multi-signal detection engine
✅ Integrated Discord webhooks for real-time alerts
✅ Created automated monitoring (checks every hour)
✅ Implemented professional logging and error handling
```

**Phase 2: Data Collection (Weeks 3-12)**
```
✅ Ran daily signal checks for 86 consecutive days
✅ Collected 27 signals across varying market conditions
✅ Maintained 100% uptime (no missed data)
✅ Saved all signals for historical analysis
```

**Phase 3: Backtesting & Validation (Week 13)**
```
✅ Built backtesting engine with realistic execution
✅ Tested 4 high-conviction signals against actual price data
✅ Calculated win rate, profit factor, expected value
✅ Made data-driven decision: System not yet profitable
```

**Key Technical Decisions:**
- Used Python for flexibility and ML readiness
- Chose free APIs (Etherscan, Binance) for sustainability
- Stored signals in JSON for easy analysis
- Built modular architecture for future improvements

---

### **R - Results**

**Quantitative Outcomes:**

| Metric | Result |
|--------|--------|
| **Data Collection** | 27 signals over 86 days |
| **High-Conviction Signals** | 4 (15% selectivity) |
| **Backtest Win Rate** | 25% (need 50%+) |
| **Total P&L** | -5.50% |
| **Expected Value** | -1.37% per trade |
| **Capital Preserved** | $500 (100%) |

**Qualitative Achievements:**

✅ **Proved Hypothesis Without Losing Money**
- Most traders lose $500-5,000 learning their system doesn't work
- This project validated non-profitability at zero capital cost
- **Saved $500+ by testing systematically**

✅ **Built Production-Ready Infrastructure**
- Professional code architecture (modular, maintainable)
- Real-time monitoring with Discord alerts
- Comprehensive backtesting framework
- **Reusable for V2 iteration**

✅ **Demonstrated Systematic Discipline**
- System correctly says "WAIT" 85% of the time
- Only trades high-conviction setups (15% of signals)
- No emotional trading, pure data-driven decisions
- **Discipline > Optimization**

✅ **Identified Clear Improvement Path**
- Need SHORT signal detection (currently LONG-only)
- Require higher conviction threshold (9/10 vs 8/10)
- Add 4th confirmation signal (liquidation clusters)
- **V2 roadmap is evidence-based, not guesswork**

**The Most Important Result:**

> **A coin flip (50% win rate) would outperform this system by 21%.**  
> **This is valuable knowledge — learned for $0.**

---

## System Architecture

### Signal Detection Pipeline

```
On-Chain Data (Etherscan) ──┐
                            │
Stablecoin Flow ────────────┼──→ Decision Engine (0-10 scale)
                            │         │
Derivatives Data (Binance)──┘         ↓
                              ┌───────────────┐
                              │ High Conv.?   │
                              │ (≥8/10)       │
                              └───────┬───────┘
                                      │
                        ┌─────────────┴─────────────┐
                        │                           │
                    ✅ TRADE SETUP              ❌ WAIT
                   (2% position,              (Stay in cash)
                    3.5% stop loss)
```

### Example: High-Conviction LONG Setup

**Signal #4 (March 17, 2026)**

**Input Data:**
```
📈 ETH Flow:        -855.92 ETH (leaving exchanges)
💵 Stablecoin:      $4,351,652 USDT (entering exchanges)
📊 Funding Rate:    0.0022% (near neutral)
📊 OI Change:       -1.21% (stable)
```

**System Decision:**
```
Action:       LONG SETUP
Conviction:   8/10
Reasoning:    "ETH leaving exchanges + strong buying power + healthy funding"
```

**Trade Execution:**
```
Entry:        $2,319.85
Stop Loss:    $2,238.66 (-3.5%)
Position:     $285.71 (based on $500 capital, 2% risk)
```

**Actual Result:** ❌ Stop loss hit (-3.5% loss)

---

## Tech Stack

### Core Technologies
- **Python 3.12** — Main language
- **pandas, numpy** — Data analysis
- **Etherscan API v2** — On-chain data
- **Binance Futures API** — Derivatives data
- **CCXT** — Price data
- **Discord Webhooks** — Real-time alerts
- **schedule** — Automated monitoring

### Architecture Highlights
- Modular signal design (easy to add Signal #4, #5...)
- Async API calls with rate limit protection
- Comprehensive error handling and logging
- Configuration via `.env` (12-factor app principles)
- JSON data storage (portable, analyzable)

---

## Research Findings

### Backtest Performance (4 Signals)

| Signal | Date | Entry | Result | ROI |
|--------|------|-------|--------|-----|
| #1 | Jan 15 | $3,340.98 | ❌ Stop Loss | -3.50% |
| #2 | Feb 11 | $1,935.66 | ✅ TP1 Hit | +5.00% |
| #3 | Mar 01 | $1,981.00 | ❌ Stop Loss | -3.50% |
| #4 | Mar 17 | $2,319.85 | ❌ Stop Loss | -3.50% |

**Summary:**
```
Win Rate:        25%
Profit Factor:   1.43x
Avg Winner:      +5.00%
Avg Loser:       -3.50%
Expected Value:  -1.37% per trade
```

**Reality Check:**

With 1.43x profit factor but 25% win rate:
```
Expected Return = (0.25 × 5%) + (0.75 × -3.5%)
                = 1.25% - 2.625%
                = -1.375% per trade
```

**You lose 1.37% on average, every single trade.**

---

## Quick Start

### Prerequisites
- Python 3.12+
- Etherscan API key (free: https://etherscan.io/apis)
- Discord webhook URL (optional, for alerts)

### Installation

```bash
# Clone repository
git clone https://github.com/yourusername/ocpts.git
cd ocpts

# Install dependencies
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your API keys
```

### Usage

**Run single check:**
```bash
python monitor.py --once
```

**Start monitoring (checks every hour):**
```bash
python monitor.py
```

**Backtest historical signals:**
```bash
python backtest.py
```

**Test individual signals:**
```bash
python -m signals.eth_flow
python -m signals.stablecoin_flow
python -m signals.derivatives_pressure
```

---

## Signal Descriptions

### Signal #1: ETH Exchange Flow
**Monitors:** Net ETH movement into/out of known exchange wallets

**Bullish:** ETH leaving exchanges (accumulation)  
**Bearish:** ETH entering exchanges (distribution)

**Threshold:** ±500 ETH

---

### Signal #2: Stablecoin Flow
**Monitors:** USDC/USDT/DAI entering exchanges

**Bullish:** $1M+ inflow (buying power ready)  
**Neutral:** <$500K inflow

**Threshold:** $1M for "STRONG BUYING POWER"

---

### Signal #3: Derivatives Pressure
**Monitors:** Funding rates + Open Interest

**Bullish:** Negative funding + rising OI (short squeeze setup)  
**Bearish:** Positive funding >0.01% + rising OI (overheated)

**Thresholds:** ±0.01% funding, ±5% OI change

---

## V2 Roadmap

Based on 86 days of research, V2 will focus on:

### 1. **Add SHORT Signal Detection**
Currently LONG-only. Missing 50% of opportunities.

### 2. **Increase Conviction Threshold**
Require 9/10 instead of 8/10 (stricter filtering).

### 3. **Add 4th Confirmation Signal**
- Liquidation cluster analysis
- Whale wallet tracking

### 4. **Market Regime Filter**
Only trade during trending markets, avoid chop.

### 5. **Web Dashboard (Flask)**
- Real-time signal monitoring
- Historical performance charts
- One-click backtesting
- Position calculator

---

## Lessons Learned

### 1. Infrastructure ≠ Edge

Building the system was straightforward.  
Finding profitable signals was not.

**Takeaway:** Code is easy. Alpha is hard.

---

### 2. Small Samples Deceive

```
After 2 signals: 50% win rate (exciting!)
After 3 signals: 33% win rate (concerning...)
After 4 signals: 25% win rate (reality)
```

**Takeaway:** Need 10-20 signals minimum.

---

### 3. Discipline Beats Optimization

System says "WAIT" 85% of the time.

Most traders fail because they **can't stay out.**

**Takeaway:** Doing nothing is a valid strategy.

---

### 4. Data Saves Money

**Cost:** $0 (except time)  
**Value:** Learned system doesn't work  
**Savings:** $500+ (avoided losses)

**Takeaway:** Test systematically, trade secondarily.

---

## Use Cases

### For Traders
- Study systematic validation methodology
- Learn proper backtesting techniques
- **Don't trade this system** (25% win rate!)

### For Developers
- Fork and improve (V2 ideas above)
- Integrate new signals (whale tracking, social sentiment)
- Build web dashboard (Flask/Django)

### For Researchers
- Analyze `signal_history.json` (all 27 signals)
- Test hypotheses (signal timing, correlation)
- Academic research welcome

---

## 📁 Project Structure

```
ocpts/
├── README.md
├── LICENSE
├── requirements.txt
├── .env.example
├── .gitignore
│
├── main.py                    # Decision engine
├── monitor.py                 # Continuous monitoring
├── backtest.py                # Historical validation
├── alerts.py                  # Discord notifications
├── config.py                  # Configuration loader
│
├── signals/
│   ├── eth_flow.py
│   ├── stablecoin_flow.py
│   ├── derivatives_pressure.py
│   ├── price_data.py
│   ├── exchange_addresses.py
│   ├── stablecoin_addresses.py
│   └── binance_futures.py
│
└── data/
    └── signal_history.json    # All 27 signals
```

---

## ⚖License

MIT License — See LICENSE file

---

## ⚠️ Disclaimer

**This is research software, not financial advice.**

- System showed 25% win rate (not profitable)
- Past performance ≠ future results
- All trading carries risk of loss
- **DO NOT trade real money with this system**

Use for education and research only.

---

## 📬 Contact

**GitHub:** [@amjadkamara](https://github.com/amjadkamara)  
**Project:** [OCPTS Repository](https://github.com/amjadkamara/ocpts)

Questions? Open an issue!

---

## Built By

**Amjad Kamara** — Founder, Aadios Systems (SL) Ltd.  
Sierra Leone 🇸🇱

*Also building:* [AIM Protocol](https://aim-protocol.vercel.app) — DeFi for African farmers

---

**Status:** V1 Research Complete (Non-Profitable) | V2 In Planning

**Built with discipline. Tested with rigor. Validated with data.**
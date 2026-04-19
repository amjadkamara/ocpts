"""
Signal #3: Derivatives Pressure
Tracks funding rates and open interest to detect positioning extremes.
"""

import pandas as pd
from .binance_futures import (
    get_funding_rate,
    get_open_interest,
    get_open_interest_history
)


def analyze_funding_pressure(symbol="ETHUSDT"):
    """
    Analyze funding rate to detect crowded positioning.

    Returns:
        dict with funding analysis
    """
    print("📊 Analyzing Funding Rate Pressure...")

    df = get_funding_rate(symbol)

    if df is None or len(df) == 0:
        return None

    # Current vs historical
    current_rate = df.iloc[0]['fundingRate']
    avg_7d = df.head(21)['fundingRate'].mean()  # 21 periods = 7 days at 8h intervals
    avg_30d = df['fundingRate'].mean()

    # Deviation from baseline
    deviation_7d = current_rate - avg_7d
    deviation_30d = current_rate - avg_30d

    # Classify funding pressure
    if current_rate > 0.01:  # >0.01% = crowded long
        pressure = "🔴 CROWDED LONG"
        risk = "HIGH"
    elif current_rate < -0.01:  # <-0.01% = crowded short
        pressure = "🟢 CROWDED SHORT"
        risk = "HIGH"
    elif abs(current_rate) < 0.005:  # Near neutral
        pressure = "⚪ NEUTRAL"
        risk = "LOW"
    else:
        pressure = "🟡 MODERATE"
        risk = "MEDIUM"

    result = {
        'current_rate': current_rate,
        'avg_7d': avg_7d,
        'avg_30d': avg_30d,
        'deviation_7d': deviation_7d,
        'deviation_30d': deviation_30d,
        'pressure': pressure,
        'risk_level': risk,
        'annualized_cost': current_rate * 3 * 365  # 3 times daily, 365 days
    }

    return result


def analyze_open_interest(symbol="ETHUSDT", hours=24):
    """
    Analyze open interest changes to detect position building.

    Returns:
        dict with OI analysis
    """
    print("📊 Analyzing Open Interest Changes...")

    # Get current OI
    current_oi = get_open_interest(symbol)

    if current_oi is None:
        return None

    # Get historical OI
    periods_needed = (hours * 60) // 5  # 5-minute intervals
    oi_hist = get_open_interest_history(symbol, period="5m", limit=min(periods_needed, 500))

    if oi_hist is None or len(oi_hist) == 0:
        return None

    # Calculate changes
    oi_now = oi_hist.iloc[0]['sumOpenInterest']
    oi_24h_ago = oi_hist.iloc[-1]['sumOpenInterest'] if len(oi_hist) > 0 else oi_now

    change_24h = oi_now - oi_24h_ago
    change_24h_pct = (change_24h / oi_24h_ago) * 100 if oi_24h_ago > 0 else 0

    # Classify OI change
    if change_24h_pct > 5:
        oi_signal = "🔴 HEAVY POSITION BUILDING"
        trend = "INCREASING"
    elif change_24h_pct < -5:
        oi_signal = "🟢 POSITIONS CLOSING"
        trend = "DECREASING"
    elif abs(change_24h_pct) < 2:
        oi_signal = "⚪ STABLE"
        trend = "FLAT"
    else:
        oi_signal = "🟡 MODERATE CHANGE"
        trend = "INCREASING" if change_24h_pct > 0 else "DECREASING"

    result = {
        'current_oi': oi_now,
        'oi_24h_ago': oi_24h_ago,
        'change_24h': change_24h,
        'change_24h_pct': change_24h_pct,
        'signal': oi_signal,
        'trend': trend
    }

    return result


def calculate_derivatives_pressure(symbol="ETHUSDT"):
    """
    Combined derivatives pressure analysis.

    Returns:
        dict with complete derivatives state
    """
    print("=" * 60)
    print("  ANALYZING DERIVATIVES PRESSURE")
    print("=" * 60)
    print()

    # Get funding analysis
    funding = analyze_funding_pressure(symbol)

    if funding is None:
        print("❌ Failed to get funding data")
        return None

    print(f"✅ Funding Rate: {funding['current_rate']:.4f}%")
    print(f"   7d Average: {funding['avg_7d']:.4f}%")
    print(f"   Status: {funding['pressure']}")
    print()

    # Get OI analysis
    oi = analyze_open_interest(symbol)

    if oi is None:
        print("❌ Failed to get OI data")
        return None

    print(f"✅ Open Interest: {oi['current_oi']:,.0f} ETH")
    print(f"   24h Change: {oi['change_24h_pct']:+.2f}%")
    print(f"   Status: {oi['signal']}")
    print()

    # Combined interpretation
    combined_signal = interpret_derivatives(funding, oi)

    result = {
        'funding': funding,
        'open_interest': oi,
        'combined_signal': combined_signal,
        'timestamp': pd.Timestamp.now()
    }

    return result


def interpret_derivatives(funding, oi):
    """
    Interpret combined funding + OI signals.

    Returns decision-ready signal.
    """
    funding_rate = funding['current_rate']
    oi_trend = oi['trend']
    oi_change = oi['change_24h_pct']

    # High-conviction scenarios

    # 1. Crowded long + positions building = danger
    if funding_rate > 0.01 and oi_trend == "INCREASING":
        return {
            'signal': '🔴 OVERHEATED LONG',
            'bias': 'BEARISH',
            'conviction': 'HIGH',
            'note': 'Crowded positioning + building leverage = reversal risk'
        }

    # 2. Crowded short + positions building = squeeze setup
    elif funding_rate < -0.01 and oi_trend == "INCREASING":
        return {
            'signal': '🟢 SHORT SQUEEZE SETUP',
            'bias': 'BULLISH',
            'conviction': 'HIGH',
            'note': 'Crowded shorts + building leverage = squeeze risk'
        }

    # 3. Neutral funding + positions closing = healthy consolidation
    elif abs(funding_rate) < 0.005 and oi_trend == "DECREASING":
        return {
            'signal': '⚪ HEALTHY RESET',
            'bias': 'NEUTRAL',
            'conviction': 'LOW',
            'note': 'Leverage being removed, waiting for next setup'
        }

    # 4. Neutral funding + positions building = directional move incoming
    elif abs(funding_rate) < 0.005 and oi_trend == "INCREASING":
        return {
            'signal': '🟡 BUILDING MOMENTUM',
            'bias': 'NEUTRAL',
            'conviction': 'MEDIUM',
            'note': 'Fresh positioning, direction unclear yet'
        }

    # 5. Default: neutral/mixed
    else:
        return {
            'signal': '⚪ MIXED SIGNALS',
            'bias': 'NEUTRAL',
            'conviction': 'LOW',
            'note': 'No clear derivatives pressure'
        }


if __name__ == "__main__":
    result = calculate_derivatives_pressure()

    if result:
        print("=" * 60)
        print("📊 DERIVATIVES PRESSURE SUMMARY")
        print("=" * 60)

        combined = result['combined_signal']

        print(f"\n  Signal: {combined['signal']}")
        print(f"  Bias: {combined['bias']}")
        print(f"  Conviction: {combined['conviction']}")
        print(f"  Note: {combined['note']}")

        print("\n" + "=" * 60)
        print("📈 DETAILED METRICS")
        print("=" * 60)

        funding = result['funding']
        print(f"\n  Funding Rate: {funding['current_rate']:.4f}%")
        print(f"  Annualized Cost: {funding['annualized_cost']:.2f}%")
        print(f"  Risk Level: {funding['risk_level']}")

        oi = result['open_interest']
        print(f"\n  Open Interest: {oi['current_oi']:,.0f} ETH")
        print(f"  24h Change: {oi['change_24h']:+,.0f} ETH ({oi['change_24h_pct']:+.2f}%)")
        print(f"  Trend: {oi['trend']}")

        print("\n" + "=" * 60)
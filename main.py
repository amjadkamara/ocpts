"""
OCPTS Main Decision Engine
Combines all signals to produce trade decisions.
"""

from signals.eth_flow import calculate_net_flow
from signals.stablecoin_flow import calculate_stablecoin_flow
from signals.derivatives_pressure import calculate_derivatives_pressure
import pandas as pd


def analyze_market_state():
    """
    Run all signals and combine into unified market assessment.
    """
    print("=" * 70)
    print("        OCPTS: ON-CHAIN PRESSURE TRADING SYSTEM")
    print("=" * 70)
    print()

    # Collect all signals
    print("🔄 Collecting signals...\n")

    signal_1 = calculate_net_flow(hours=24)
    print()

    signal_2 = calculate_stablecoin_flow(hours=24)
    print()

    signal_3 = calculate_derivatives_pressure()
    print()

    if not all([signal_1, signal_2, signal_3]):
        print("❌ Failed to collect all signals. Check data sources.")
        return None

    # Build unified state
    market_state = {
        'timestamp': pd.Timestamp.now(),
        'eth_flow': signal_1,
        'stablecoin_flow': signal_2,
        'derivatives': signal_3,
    }

    # Generate decision
    decision = make_decision(market_state)

    # Display results
    display_decision(market_state, decision)

    return {
        'market_state': market_state,
        'decision': decision
    }


def make_decision(state):
    """
    Decision logic: Combine all signals into actionable output.

    High-conviction setups require MULTIPLE confirmations.
    """

    # Extract signals
    eth_signal = state['eth_flow']['signal']
    stable_signal = state['stablecoin_flow']['signal']
    deriv_signal = state['derivatives']['combined_signal']['signal']
    deriv_bias = state['derivatives']['combined_signal']['bias']

    eth_flow = state['eth_flow']['net_flow_eth']
    stable_inflow = state['stablecoin_flow']['inflow_usd']
    funding_rate = state['derivatives']['funding']['current_rate']
    oi_trend = state['derivatives']['open_interest']['trend']

    # Decision framework
    decision = {
        'action': 'WAIT',
        'bias': 'NEUTRAL',
        'conviction': 0,  # 0-10 scale
        'reasoning': [],
        'conditions': []
    }

    # === BULLISH SCENARIOS ===

    # Scenario 1: Strong accumulation + buying power + healthy derivatives
    if ("ACCUMULATION" in eth_signal and
            "STRONG" in stable_signal and
            funding_rate < 0.01):
        decision['action'] = 'LONG SETUP'
        decision['bias'] = 'BULLISH'
        decision['conviction'] = 8
        decision['reasoning'].append("ETH leaving exchanges + strong buying power + healthy funding")
        decision['conditions'].append("All 3 signals confirm bullish structure")

    # Scenario 2: Moderate accumulation + buying power
    elif ("ACCUMULATION" in eth_signal and
          "BUYING POWER" in stable_signal):
        decision['action'] = 'LONG BIAS'
        decision['bias'] = 'BULLISH'
        decision['conviction'] = 6
        decision['reasoning'].append("ETH accumulation + buying power present")
        decision['conditions'].append("2 of 3 signals bullish, derivatives neutral")

    # Scenario 3: Short squeeze setup
    elif "SHORT SQUEEZE" in deriv_signal and stable_signal != "⚪ NEUTRAL":
        decision['action'] = 'LONG SETUP'
        decision['bias'] = 'BULLISH'
        decision['conviction'] = 7
        decision['reasoning'].append("Crowded shorts + buying power = squeeze potential")
        decision['conditions'].append("Derivatives + stablecoins aligned")

    # === BEARISH SCENARIOS ===

    # Scenario 4: Strong distribution + no buying power + crowded long
    elif ("DISTRIBUTION" in eth_signal and
          stable_signal == "⚪ NEUTRAL" and
          funding_rate > 0.01):
        decision['action'] = 'SHORT SETUP'
        decision['bias'] = 'BEARISH'
        decision['conviction'] = 8
        decision['reasoning'].append("ETH entering exchanges + no buying power + crowded longs")
        decision['conditions'].append("All 3 signals confirm bearish structure")

    # Scenario 5: Distribution + overheated derivatives
    elif ("DISTRIBUTION" in eth_signal and
          "OVERHEATED" in deriv_signal):
        decision['action'] = 'SHORT BIAS'
        decision['bias'] = 'BEARISH'
        decision['conviction'] = 6
        decision['reasoning'].append("ETH distribution + overheated positioning")
        decision['conditions'].append("On-chain + derivatives bearish")

    # === NEUTRAL / WAIT SCENARIOS ===

    # Scenario 6: Buying power staged but no confirmation
    elif "STRONG" in stable_signal and eth_signal == "⚪ NEUTRAL":
        decision['action'] = 'MONITOR'
        decision['bias'] = 'CAUTIOUSLY BULLISH'
        decision['conviction'] = 3
        decision['reasoning'].append("Buying power present but no ETH accumulation yet")
        decision['conditions'].append("Watch for ETH flow to confirm")

    # Scenario 7: All signals neutral
    else:
        decision['action'] = 'WAIT'
        decision['bias'] = 'NEUTRAL'
        decision['conviction'] = 0
        decision['reasoning'].append("No clear directional pressure")
        decision['conditions'].append("Market in consolidation/wait mode")

    return decision


def display_decision(state, decision):
    """
    Display unified decision output.
    """
    print("=" * 70)
    print("📊 SIGNAL SUMMARY")
    print("=" * 70)

    print(f"\n  📈 ETH Flow:        {state['eth_flow']['signal']}")
    print(f"     Net Flow:        {state['eth_flow']['net_flow_eth']:+.2f} ETH")

    print(f"\n  💵 Stablecoin:      {state['stablecoin_flow']['signal']}")
    print(f"     Inflow:          ${state['stablecoin_flow']['inflow_usd']:,.2f}")

    deriv = state['derivatives']['combined_signal']
    print(f"\n  📊 Derivatives:     {deriv['signal']}")
    print(f"     Bias:            {deriv['bias']}")
    print(f"     Conviction:      {deriv['conviction']}")

    print("\n" + "=" * 70)
    print("🎯 TRADING DECISION")
    print("=" * 70)

    print(f"\n  Action:       {decision['action']}")
    print(f"  Bias:         {decision['bias']}")
    print(f"  Conviction:   {decision['conviction']}/10")

    print(f"\n  Reasoning:")
    for reason in decision['reasoning']:
        print(f"    • {reason}")

    print(f"\n  Conditions:")
    for condition in decision['conditions']:
        print(f"    • {condition}")

    print("\n" + "=" * 70)

    # Action guidance
    if decision['conviction'] >= 7:
        print("✅ HIGH CONVICTION SETUP")
        print("   → Consider position (with proper risk management)")
    elif decision['conviction'] >= 5:
        print("🟡 MODERATE SETUP")
        print("   → Watch closely, prepare for entry")
    elif decision['conviction'] >= 3:
        print("⚪ LOW CONVICTION")
        print("   → Monitor, but no action yet")
    else:
        print("❌ NO SETUP")
        print("   → Stay in cash, wait for clarity")

    print("=" * 70)


if __name__ == "__main__":
    result = analyze_market_state()
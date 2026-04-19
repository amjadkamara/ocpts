"""
OCPTS Backtesting Engine
Tests historical signals against actual price movements.
"""

import json
import pandas as pd
from datetime import datetime, timedelta
from colorama import Fore, Style, init
import config
from signals.price_data import get_eth_price_at_time, get_eth_price_range

init(autoreset=True)

# =============================================================================
# BACKTEST CONFIGURATION
# =============================================================================

STOP_LOSS_PCT = 3.5  # Stop loss percentage below entry
TAKE_PROFIT_LEVELS = [5, 10, 15]  # Partial take profits
MAX_HOLD_DAYS = 7  # Maximum days to hold position
POSITION_SIZES = [0.5, 0.3, 0.2]  # Split position across TP levels


# =============================================================================
# LOAD HISTORICAL SIGNALS
# =============================================================================

def load_signal_history():
    """Load all historical signals from JSON."""
    history_file = f"{config.DATA_DIR}/signal_history.json"

    try:
        with open(history_file, 'r') as f:
            signals = json.load(f)
        return signals
    except FileNotFoundError:
        print(f"{Fore.RED}❌ No signal history found at {history_file}{Style.RESET_ALL}")
        return []
    except Exception as e:
        print(f"{Fore.RED}❌ Error loading signals: {e}{Style.RESET_ALL}")
        return []


# =============================================================================
# SIMULATE TRADE
# =============================================================================

def simulate_trade(signal):
    """
    Simulate a trade based on historical signal.

    Args:
        signal: Dict with signal data

    Returns:
        Dict with trade results
    """

    # Parse signal timestamp
    signal_time = pd.to_datetime(signal['timestamp'])

    print(f"\n{'=' * 70}")
    print(f"{Fore.CYAN}📊 SIMULATING TRADE{Style.RESET_ALL}")
    print(f"{'=' * 70}")
    print(f"Signal Time: {signal_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Conviction: {signal['conviction']}/10")
    print(f"Action: {signal['action']}")
    print(f"Bias: {signal['bias']}")

    # Only backtest signals with conviction >= 7
    if signal['conviction'] < 7:
        print(f"{Fore.YELLOW}⚠️  Conviction too low for trade. Skipped.{Style.RESET_ALL}")
        return None

    # Get entry price (assume entry 5 minutes after signal)
    entry_time = signal_time + timedelta(minutes=5)
    entry_price = get_eth_price_at_time(entry_time)

    if entry_price is None:
        print(f"{Fore.RED}❌ Could not fetch entry price. Skipped.{Style.RESET_ALL}")
        return None

    print(f"\n💰 Entry Price: ${entry_price:,.2f}")

    # Calculate stop loss and take profit levels
    stop_loss = entry_price * (1 - STOP_LOSS_PCT / 100)
    take_profits = [entry_price * (1 + tp / 100) for tp in TAKE_PROFIT_LEVELS]

    print(f"🛑 Stop Loss: ${stop_loss:,.2f} (-{STOP_LOSS_PCT}%)")
    print(f"🎯 Take Profits:")
    for i, tp in enumerate(take_profits):
        print(f"   TP{i + 1}: ${tp:,.2f} (+{TAKE_PROFIT_LEVELS[i]}%)")

    # Fetch price data for holding period
    end_time = signal_time + timedelta(days=MAX_HOLD_DAYS)
    price_data = get_eth_price_range(entry_time, end_time, '5m')

    if price_data is None or len(price_data) == 0:
        print(f"{Fore.RED}❌ Could not fetch price data. Skipped.{Style.RESET_ALL}")
        return None

    print(f"\n📈 Analyzing {len(price_data)} price candles...")

    # Simulate trade execution
    trade_result = execute_simulated_trade(
        entry_price, stop_loss, take_profits,
        price_data, signal_time, signal['bias']
    )

    return trade_result


def execute_simulated_trade(entry_price, stop_loss, take_profits, price_data, signal_time, bias):
    """Execute trade simulation with price data."""

    remaining_position = 1.0  # 100% position
    total_pnl = 0.0
    exits = []

    # Track if position is still open
    position_open = True

    for idx, candle in price_data.iterrows():
        if not position_open:
            break

        low = candle['low']
        high = candle['high']
        close = candle['close']
        timestamp = candle['timestamp']

        # Check stop loss (for LONG bias)
        if bias in ['BULLISH', 'CAUTIOUSLY BULLISH']:
            if low <= stop_loss:
                # Stop loss hit
                pnl_pct = ((stop_loss - entry_price) / entry_price) * 100
                pnl = pnl_pct * remaining_position
                total_pnl += pnl

                exits.append({
                    'type': 'STOP LOSS',
                    'price': stop_loss,
                    'time': timestamp,
                    'position_pct': remaining_position * 100,
                    'pnl_pct': pnl_pct,
                    'pnl_contribution': pnl
                })

                position_open = False
                break

        # Check take profits
        for i, tp_price in enumerate(take_profits):
            if high >= tp_price and remaining_position > 0:
                # Take profit hit
                position_exit = POSITION_SIZES[i]

                if position_exit > remaining_position:
                    position_exit = remaining_position

                pnl_pct = ((tp_price - entry_price) / entry_price) * 100
                pnl = pnl_pct * position_exit
                total_pnl += pnl

                exits.append({
                    'type': f'TP{i + 1}',
                    'price': tp_price,
                    'time': timestamp,
                    'position_pct': position_exit * 100,
                    'pnl_pct': pnl_pct,
                    'pnl_contribution': pnl
                })

                remaining_position -= position_exit

                if remaining_position <= 0.01:  # Close to zero
                    position_open = False
                    break

    # If position still open after max hold time, exit at market
    if position_open and remaining_position > 0:
        exit_price = price_data.iloc[-1]['close']
        exit_time = price_data.iloc[-1]['timestamp']

        pnl_pct = ((exit_price - entry_price) / entry_price) * 100
        pnl = pnl_pct * remaining_position
        total_pnl += pnl

        exits.append({
            'type': 'TIME EXIT',
            'price': exit_price,
            'time': exit_time,
            'position_pct': remaining_position * 100,
            'pnl_pct': pnl_pct,
            'pnl_contribution': pnl
        })

    # Print results
    print(f"\n{'=' * 70}")
    print(f"{Fore.CYAN}📊 TRADE RESULTS{Style.RESET_ALL}")
    print(f"{'=' * 70}")

    for exit in exits:
        color = Fore.GREEN if exit['pnl_contribution'] > 0 else Fore.RED
        print(f"{color}{exit['type']:12} @ ${exit['price']:>8,.2f} | "
              f"{exit['position_pct']:>5.1f}% position | "
              f"{exit['pnl_pct']:>+6.2f}% | "
              f"Contribution: {exit['pnl_contribution']:>+6.2f}%{Style.RESET_ALL}")

    print(f"{'=' * 70}")

    # Determine if winner or loser
    is_winner = total_pnl > 0

    color = Fore.GREEN if is_winner else Fore.RED
    print(f"{color}{'🎉 WINNER' if is_winner else '❌ LOSER'}: Total P&L: {total_pnl:+.2f}%{Style.RESET_ALL}")

    return {
        'signal_time': signal_time,
        'entry_price': entry_price,
        'exits': exits,
        'total_pnl_pct': total_pnl,
        'is_winner': is_winner
    }


# =============================================================================
# BACKTEST RUNNER
# =============================================================================

def run_backtest():
    """Run backtest on all historical signals."""

    print("=" * 70)
    print(f"{Fore.CYAN}🔬 OCPTS BACKTESTING ENGINE{Style.RESET_ALL}")
    print("=" * 70)
    print()

    signals = load_signal_history()

    if not signals:
        print(f"{Fore.YELLOW}⚠️  No signals to backtest.{Style.RESET_ALL}")
        return

    print(f"📊 Found {len(signals)} historical signals")
    print(f"🎯 Testing signals with conviction >= 7/10")
    print()

    # Filter signals worth testing
    testable_signals = [s for s in signals if s['conviction'] >= 7]

    print(f"✅ {len(testable_signals)} signals meet criteria")
    print()

    if len(testable_signals) == 0:
        print(f"{Fore.YELLOW}⚠️  No high-conviction signals to test yet.{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}   Keep monitoring until conviction >= 7 signals appear.{Style.RESET_ALL}")
        return

    # Run simulations
    results = []

    for i, signal in enumerate(testable_signals, 1):
        print(f"\n{'#' * 70}")
        print(f"SIGNAL {i}/{len(testable_signals)}")
        print(f"{'#' * 70}")

        result = simulate_trade(signal)

        if result:
            results.append(result)

    # Generate report
    if results:
        print(f"\n\n{'=' * 70}")
        print(f"{Fore.CYAN}📈 BACKTEST SUMMARY{Style.RESET_ALL}")
        print(f"{'=' * 70}")

        generate_backtest_report(results)


# =============================================================================
# PERFORMANCE METRICS
# =============================================================================

def generate_backtest_report(results):
    """Generate performance metrics from backtest results."""

    total_trades = len(results)
    winners = [r for r in results if r['is_winner']]
    losers = [r for r in results if not r['is_winner']]

    win_count = len(winners)
    loss_count = len(losers)
    win_rate = (win_count / total_trades * 100) if total_trades > 0 else 0

    total_pnl = sum(r['total_pnl_pct'] for r in results)
    avg_pnl = total_pnl / total_trades if total_trades > 0 else 0

    avg_win = sum(r['total_pnl_pct'] for r in winners) / win_count if win_count > 0 else 0
    avg_loss = sum(r['total_pnl_pct'] for r in losers) / loss_count if loss_count > 0 else 0

    # Print report
    print(f"\n📊 Total Trades: {total_trades}")
    print(f"✅ Winners: {win_count} ({win_rate:.1f}%)")
    print(f"❌ Losers: {loss_count} ({100 - win_rate:.1f}%)")
    print()
    print(f"💰 Total P&L: {total_pnl:+.2f}%")
    print(f"📈 Average Trade: {avg_pnl:+.2f}%")
    print(f"🎯 Average Winner: {avg_win:+.2f}%")
    print(f"🛑 Average Loser: {avg_loss:+.2f}%")

    if avg_loss != 0:
        profit_factor = abs(avg_win / avg_loss)
        print(f"⚖️  Profit Factor: {profit_factor:.2f}x")

    print()

    # Evaluation
    if win_rate >= 50 and avg_pnl > 0:
        print(f"{Fore.GREEN}✅ SYSTEM SHOWS POSITIVE EDGE{Style.RESET_ALL}")
    elif total_trades < 10:
        print(f"{Fore.YELLOW}⚠️  SAMPLE SIZE TOO SMALL (need 10+ trades){Style.RESET_ALL}")
    else:
        print(f"{Fore.RED}❌ SYSTEM NEEDS REFINEMENT{Style.RESET_ALL}")

    print("=" * 70)


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    run_backtest()
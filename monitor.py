"""
OCPTS Continuous Monitoring System
Runs signal analysis on schedule and sends alerts.
"""

import schedule
import time
import json
import os
from datetime import datetime
from colorama import Fore, Style, init
import config
from main import analyze_market_state
from alerts import send_discord_alert

init(autoreset=True)

# =============================================================================
# SETUP
# =============================================================================

# Create directories if they don't exist
os.makedirs(config.DATA_DIR, exist_ok=True)
os.makedirs(config.LOG_DIR, exist_ok=True)

SIGNAL_HISTORY_FILE = os.path.join(config.DATA_DIR, "signal_history.json")
LOG_FILE = os.path.join(config.LOG_DIR, "ocpts.log")

# Track last known state to detect changes
last_state = {
    'conviction': 0,
    'action': 'WAIT',
    'bias': 'NEUTRAL'
}


# =============================================================================
# LOGGING
# =============================================================================

def log_message(message, level="INFO"):
    """Write log message to file and console."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] [{level}] {message}"

    # Console output with colors
    if level == "ERROR":
        print(f"{Fore.RED}{log_entry}{Style.RESET_ALL}")
    elif level == "WARNING":
        print(f"{Fore.YELLOW}{log_entry}{Style.RESET_ALL}")
    elif level == "SUCCESS":
        print(f"{Fore.GREEN}{log_entry}{Style.RESET_ALL}")
    elif level == "ALERT":
        print(f"{Fore.CYAN}{log_entry}{Style.RESET_ALL}")
    else:
        print(log_entry)

    # Write to log file
    if config.LOG_ALL_CHECKS or level in ["ERROR", "WARNING", "ALERT", "SUCCESS"]:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(log_entry + "\n")


# =============================================================================
# SIGNAL HISTORY
# =============================================================================

def load_signal_history():
    """Load historical signals from file."""
    if os.path.exists(SIGNAL_HISTORY_FILE):
        try:
            with open(SIGNAL_HISTORY_FILE, "r") as f:
                return json.load(f)
        except Exception as e:
            log_message(f"Failed to load signal history: {e}", "ERROR")
            return []
    return []


def save_signal_to_history(result):
    """Save signal result to history file."""
    if not config.SAVE_SIGNAL_HISTORY:
        return

    history = load_signal_history()

    # Create history entry
    entry = {
        'timestamp': datetime.now().isoformat(),
        'conviction': result['decision']['conviction'],
        'action': result['decision']['action'],
        'bias': result['decision']['bias'],
        'eth_flow': result['market_state']['eth_flow']['net_flow_eth'],
        'stablecoin_inflow': result['market_state']['stablecoin_flow']['inflow_usd'],
        'funding_rate': result['market_state']['derivatives']['funding']['current_rate'],
        'oi_change': result['market_state']['derivatives']['open_interest']['change_24h_pct']
    }

    history.append(entry)

    # Keep only last 1000 entries
    if len(history) > 1000:
        history = history[-1000:]

    # Save
    try:
        with open(SIGNAL_HISTORY_FILE, "w") as f:
            json.dump(history, f, indent=2)
    except Exception as e:
        log_message(f"Failed to save signal history: {e}", "ERROR")


# =============================================================================
# MONITORING LOGIC
# =============================================================================

def check_signals():
    """Run signal analysis and send alerts if needed."""
    global last_state

    log_message("=" * 70)
    log_message("Starting signal check...")

    try:
        # Run analysis
        result = analyze_market_state()

        if result is None:
            log_message("Signal analysis failed", "ERROR")
            return

        decision = result['decision']
        market_state = result['market_state']

        # Log current state
        log_message(
            f"Conviction: {decision['conviction']}/10 | Action: {decision['action']} | Bias: {decision['bias']}")

        # Save to history
        save_signal_to_history(result)

        # Check if we should send alert
        should_alert = False
        alert_reason = ""

        # Alert on high conviction
        if decision['conviction'] >= config.MIN_CONVICTION_ALERT:
            should_alert = True
            alert_reason = f"High conviction ({decision['conviction']}/10) detected"

        # Alert on significant state change
        elif config.ALERT_ON_SIGNAL_CHANGE:
            if (decision['action'] != last_state['action'] and
                    decision['conviction'] >= 5):
                should_alert = True
                alert_reason = f"State changed: {last_state['action']} → {decision['action']}"

        # Send alert if needed
        if should_alert:
            log_message(f"🚨 ALERT: {alert_reason}", "ALERT")
            success = send_discord_alert(decision, market_state)

            if success:
                log_message("Discord alert sent successfully", "SUCCESS")
            else:
                log_message("Failed to send Discord alert", "WARNING")
        else:
            log_message(f"No alert needed (Conviction: {decision['conviction']}/10)")

        # Update last known state
        last_state = {
            'conviction': decision['conviction'],
            'action': decision['action'],
            'bias': decision['bias']
        }

        log_message("Signal check complete")

        # Show signal history stats
        history = load_signal_history()
        high_conviction = [s for s in history if s['conviction'] >= 7]
        log_message(f"📊 Signal History: {len(history)} total | {len(high_conviction)}/10 high-conviction")

        log_message("=" * 70)

    except Exception as e:
        log_message(f"Error during signal check: {e}", "ERROR")
        import traceback
        log_message(traceback.format_exc(), "ERROR")


# =============================================================================
# SCHEDULER
# =============================================================================

def start_monitoring():
    """Start continuous monitoring with schedule."""

    print("=" * 70)
    print(f"{Fore.CYAN}🚀 OCPTS MONITORING SYSTEM STARTING{Style.RESET_ALL}")
    print("=" * 70)
    print()
    print(f"  📊 Check Interval: {config.CHECK_INTERVAL_MINUTES} minutes")
    print(f"  🔔 Min Conviction Alert: {config.MIN_CONVICTION_ALERT}/10")
    print(f"  💰 Trading Capital: ${config.TRADING_CAPITAL_USD:,.2f}")
    print(f"  ⚠️  Max Risk/Trade: {config.MAX_RISK_PER_TRADE_PCT}%")
    print(f"  🔕 Quiet Hours: {config.NOTIFICATION_QUIET_START} - {config.NOTIFICATION_QUIET_END}")
    print()
    print(f"  📁 Data Directory: {config.DATA_DIR}")
    print(f"  📝 Log File: {LOG_FILE}")
    print()
    print("=" * 70)
    print()

    # Run once immediately
    log_message("Running initial signal check...", "INFO")
    check_signals()

    # Schedule recurring checks
    schedule.every(config.CHECK_INTERVAL_MINUTES).minutes.do(check_signals)

    log_message(f"Monitoring active. Checking every {config.CHECK_INTERVAL_MINUTES} minutes.", "SUCCESS")
    print()
    print(f"{Fore.GREEN}✅ System is now monitoring. Press Ctrl+C to stop.{Style.RESET_ALL}")
    print()

    # Run scheduler
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)

    except KeyboardInterrupt:
        print()
        log_message("Monitoring stopped by user", "INFO")
        print()
        print(f"{Fore.YELLOW}👋 OCPTS monitoring stopped.{Style.RESET_ALL}")


# =============================================================================
# MANUAL MODE
# =============================================================================

def run_once():
    """Run a single signal check without continuous monitoring."""

    print("=" * 70)
    print(f"{Fore.CYAN}📊 OCPTS SINGLE CHECK MODE{Style.RESET_ALL}")
    print("=" * 70)
    print()

    check_signals()

    print()
    print(f"{Fore.GREEN}✅ Check complete.{Style.RESET_ALL}")


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--once":
        # Run once and exit
        run_once()
    else:
        # Start continuous monitoring
        if not config.CONTINUOUS_MONITORING:
            print(f"{Fore.YELLOW}⚠️  Continuous monitoring is disabled in config.{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}   Set CONTINUOUS_MONITORING=true in .env to enable.{Style.RESET_ALL}")
            print()
            print("Running single check instead...")
            print()
            run_once()
        else:
            start_monitoring()
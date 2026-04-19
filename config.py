"""
Configuration loader for OCPTS.
Loads all settings from .env file.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# =============================================================================
# API KEYS
# =============================================================================
ETHERSCAN_API_KEY = os.getenv("ETHERSCAN_API_KEY")

# =============================================================================
# DISCORD NOTIFICATIONS
# =============================================================================
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")
DISCORD_USERNAME = os.getenv("DISCORD_USERNAME", "OCPTS_Intelligence")
DISCORD_AVATAR_URL = os.getenv("DISCORD_AVATAR_URL", "")

# =============================================================================
# ALERT SETTINGS
# =============================================================================
MIN_CONVICTION_ALERT = int(os.getenv("MIN_CONVICTION_ALERT", "7"))
ALERT_ON_SIGNAL_CHANGE = os.getenv("ALERT_ON_SIGNAL_CHANGE", "true").lower() == "true"
ALERT_HIGH_CONVICTION_ONLY = os.getenv("ALERT_HIGH_CONVICTION_ONLY", "true").lower() == "true"

# =============================================================================
# QUIET HOURS
# =============================================================================
NOTIFICATION_QUIET_START = os.getenv("NOTIFICATION_QUIET_START", "23:00")
NOTIFICATION_QUIET_END = os.getenv("NOTIFICATION_QUIET_END", "07:00")

# =============================================================================
# MONITORING
# =============================================================================
CHECK_INTERVAL_MINUTES = int(os.getenv("CHECK_INTERVAL_MINUTES", "60"))
CONTINUOUS_MONITORING = os.getenv("CONTINUOUS_MONITORING", "true").lower() == "true"
LOG_ALL_CHECKS = os.getenv("LOG_ALL_CHECKS", "true").lower() == "true"

# =============================================================================
# RISK MANAGEMENT
# =============================================================================
MAX_RISK_PER_TRADE_PCT = float(os.getenv("MAX_RISK_PER_TRADE_PCT", "2.0"))
TRADING_CAPITAL_USD = float(os.getenv("TRADING_CAPITAL_USD", "500"))
DEFAULT_STOP_LOSS_PCT = float(os.getenv("DEFAULT_STOP_LOSS_PCT", "3.5"))
TAKE_PROFIT_TARGETS = [float(x) for x in os.getenv("TAKE_PROFIT_TARGETS", "5,10,15").split(",")]

# =============================================================================
# SYSTEM SETTINGS
# =============================================================================
SAVE_SIGNAL_HISTORY = os.getenv("SAVE_SIGNAL_HISTORY", "true").lower() == "true"
DATA_DIR = os.getenv("DATA_DIR", "./data")
LOG_DIR = os.getenv("LOG_DIR", "./logs")


# =============================================================================
# VALIDATION
# =============================================================================
def validate_config():
    """Validate that required settings are configured."""
    errors = []

    if not ETHERSCAN_API_KEY:
        errors.append("ETHERSCAN_API_KEY is not set in .env")

    if DISCORD_WEBHOOK_URL and not DISCORD_WEBHOOK_URL.startswith("https://discord.com/api/webhooks/"):
        errors.append("DISCORD_WEBHOOK_URL is invalid")

    if MIN_CONVICTION_ALERT < 0 or MIN_CONVICTION_ALERT > 10:
        errors.append("MIN_CONVICTION_ALERT must be between 0 and 10")

    if CHECK_INTERVAL_MINUTES < 1:
        errors.append("CHECK_INTERVAL_MINUTES must be at least 1")

    if TRADING_CAPITAL_USD < 0:
        errors.append("TRADING_CAPITAL_USD must be positive")

    return errors


if __name__ == "__main__":
    print("=" * 60)
    print("OCPTS CONFIGURATION CHECK")
    print("=" * 60)

    errors = validate_config()

    if errors:
        print("\n❌ Configuration Errors:")
        for error in errors:
            print(f"  • {error}")
    else:
        print("\n✅ Configuration Valid")
        print(f"\n  Etherscan API: {'Configured' if ETHERSCAN_API_KEY else 'Missing'}")
        print(f"  Discord Alerts: {'Enabled' if DISCORD_WEBHOOK_URL else 'Disabled'}")
        print(f"  Min Conviction: {MIN_CONVICTION_ALERT}/10")
        print(f"  Check Interval: {CHECK_INTERVAL_MINUTES} minutes")
        print(f"  Trading Capital: ${TRADING_CAPITAL_USD:,.2f}")
        print(f"  Max Risk/Trade: {MAX_RISK_PER_TRADE_PCT}%")
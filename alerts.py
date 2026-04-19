"""
Discord notification system for OCPTS.
Sends alerts when high-conviction signals are detected.
"""

import requests
from datetime import datetime, time as dt_time
import config
from colorama import Fore, Style, init

init(autoreset=True)


def is_quiet_hours():
    """Check if current time is within quiet hours."""
    if not config.NOTIFICATION_QUIET_START or not config.NOTIFICATION_QUIET_END:
        return False

    now = datetime.now().time()

    # Parse quiet hours
    start = datetime.strptime(config.NOTIFICATION_QUIET_START, "%H:%M").time()
    end = datetime.strptime(config.NOTIFICATION_QUIET_END, "%H:%M").time()

    # Handle overnight quiet hours (e.g., 23:00 - 07:00)
    if start > end:
        return now >= start or now <= end
    else:
        return start <= now <= end


def send_discord_alert(decision, market_state):
    """
    Send Discord webhook notification for high-conviction signals.

    Args:
        decision: Decision dict from main.py
        market_state: Market state dict from main.py
    """

    # Check if Discord is configured
    if not config.DISCORD_WEBHOOK_URL:
        print(f"{Fore.YELLOW}⚠️  Discord webhook not configured. Skipping alert.{Style.RESET_ALL}")
        return False

    # Check quiet hours
    if is_quiet_hours():
        print(f"{Fore.YELLOW}🔕 Quiet hours active. Alert suppressed.{Style.RESET_ALL}")
        return False

    # Check conviction threshold
    if decision['conviction'] < config.MIN_CONVICTION_ALERT:
        print(
            f"{Fore.CYAN}ℹ️  Conviction ({decision['conviction']}/10) below threshold ({config.MIN_CONVICTION_ALERT}/10). No alert sent.{Style.RESET_ALL}")
        return False

    # Build embed
    embed = build_alert_embed(decision, market_state)

    # Send to Discord
    payload = {
        "username": config.DISCORD_USERNAME,
        "avatar_url": config.DISCORD_AVATAR_URL,
        "embeds": [embed]
    }

    try:
        response = requests.post(config.DISCORD_WEBHOOK_URL, json=payload, timeout=10)

        if response.status_code == 204:
            print(f"{Fore.GREEN}✅ Discord alert sent successfully{Style.RESET_ALL}")
            return True
        else:
            print(f"{Fore.RED}❌ Discord alert failed: {response.status_code}{Style.RESET_ALL}")
            return False

    except Exception as e:
        print(f"{Fore.RED}❌ Discord alert error: {e}{Style.RESET_ALL}")
        return False


def build_alert_embed(decision, market_state):
    """Build Discord embed for alert."""

    # Determine color based on bias
    color_map = {
        'BULLISH': 0x00ff00,  # Green
        'BEARISH': 0xff0000,  # Red
        'NEUTRAL': 0x808080,  # Gray
        'CAUTIOUSLY BULLISH': 0xffff00,  # Yellow
        'CAUTIOUSLY BEARISH': 0xff8800,  # Orange
    }

    color = color_map.get(decision['bias'], 0x808080)

    # Build conviction bar
    conviction = decision['conviction']
    bar_length = 10
    filled = '█' * conviction
    empty = '░' * (bar_length - conviction)
    conviction_bar = f"{filled}{empty}"

    # Extract signals
    eth = market_state['eth_flow']
    stable = market_state['stablecoin_flow']
    deriv = market_state['derivatives']

    # Build embed
    embed = {
        "title": f"🚨 {decision['action']} DETECTED",
        "description": f"**Conviction:** {conviction_bar} ({conviction}/10)\n**Bias:** {decision['bias']}",
        "color": color,
        "fields": [
            {
                "name": "📈 ETH Flow",
                "value": f"{eth['signal']}\nNet: {eth['net_flow_eth']:+.2f} ETH",
                "inline": True
            },
            {
                "name": "💵 Stablecoin Flow",
                "value": f"{stable['signal']}\nInflow: ${stable['inflow_usd']:,.0f}",
                "inline": True
            },
            {
                "name": "📊 Derivatives",
                "value": f"{deriv['combined_signal']['signal']}\n{deriv['combined_signal']['bias']}",
                "inline": True
            },
            {
                "name": "🎯 Reasoning",
                "value": "\n".join([f"• {r}" for r in decision['reasoning']]),
                "inline": False
            },
            {
                "name": "📋 Conditions",
                "value": "\n".join([f"• {c}" for c in decision['conditions']]),
                "inline": False
            }
        ],
        "footer": {
            "text": f"OCPTS Intelligence • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        }
    }

    # Add position sizing suggestion if high conviction
    if conviction >= 8:
        entry_suggestion = calculate_position_suggestion()
        embed['fields'].append({
            "name": "💰 Suggested Position",
            "value": entry_suggestion,
            "inline": False
        })

    return embed


def calculate_position_suggestion():
    """Calculate suggested position size based on config."""

    risk_amount = config.TRADING_CAPITAL_USD * (config.MAX_RISK_PER_TRADE_PCT / 100)
    stop_loss_pct = config.DEFAULT_STOP_LOSS_PCT

    # Position size = Risk Amount / Stop Loss %
    position_size = risk_amount / (stop_loss_pct / 100)

    suggestion = f"""
    **Capital:** ${config.TRADING_CAPITAL_USD:,.2f}
    **Max Risk:** ${risk_amount:.2f} ({config.MAX_RISK_PER_TRADE_PCT}%)
    **Stop Loss:** {stop_loss_pct}%
    **Position Size:** ${position_size:.2f}
    **Take Profits:** {', '.join([f'{tp}%' for tp in config.TAKE_PROFIT_TARGETS])}
    """

    return suggestion.strip()


def send_test_alert():
    """Send a test alert to verify Discord configuration."""

    # Mock decision and market state
    mock_decision = {
        'action': 'TEST ALERT',
        'bias': 'BULLISH',
        'conviction': 8,
        'reasoning': ['This is a test notification', 'Verifying Discord webhook'],
        'conditions': ['System is operational', 'Alerts are working']
    }

    mock_market_state = {
        'eth_flow': {
            'signal': '🟢 TEST',
            'net_flow_eth': -500.0
        },
        'stablecoin_flow': {
            'signal': '🟢 TEST',
            'inflow_usd': 1000000.0
        },
        'derivatives': {
            'combined_signal': {
                'signal': '⚪ TEST',
                'bias': 'NEUTRAL'
            }
        }
    }

    # Temporarily override quiet hours check
    original_quiet = config.NOTIFICATION_QUIET_START
    config.NOTIFICATION_QUIET_START = None

    result = send_discord_alert(mock_decision, mock_market_state)

    # Restore quiet hours
    config.NOTIFICATION_QUIET_START = original_quiet

    return result


if __name__ == "__main__":
    print("=" * 60)
    print("DISCORD ALERT SYSTEM TEST")
    print("=" * 60)
    print()

    if not config.DISCORD_WEBHOOK_URL:
        print(f"{Fore.RED}❌ DISCORD_WEBHOOK_URL not configured in .env{Style.RESET_ALL}")
        print("\nTo set up Discord webhooks:")
        print("1. Go to your Discord server")
        print("2. Server Settings → Integrations → Webhooks")
        print("3. Create New Webhook")
        print("4. Copy the Webhook URL")
        print("5. Add to .env: DISCORD_WEBHOOK_URL=your_url_here")
    else:
        print(f"{Fore.GREEN}✅ Discord webhook configured{Style.RESET_ALL}")
        print(f"   Webhook: {config.DISCORD_WEBHOOK_URL[:50]}...")
        print()

        response = input("Send test alert? (y/n): ")

        if response.lower() == 'y':
            print("\n📤 Sending test alert...")
            send_test_alert()
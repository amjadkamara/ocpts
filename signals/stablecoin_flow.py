"""
Signal #2: Stablecoin Exchange Inflow
Measures buying power moving toward exchanges.
"""

import requests
import pandas as pd
import os
import time
from dotenv import load_dotenv
from .exchange_addresses import get_exchange_addresses
from .stablecoin_addresses import get_stablecoin_addresses

load_dotenv()

ETHERSCAN_API_KEY = os.getenv("ETHERSCAN_API_KEY")
ETHERSCAN_API_V2 = "https://api.etherscan.io/v2/api"


def get_token_transfers(contract_address, address, start_block=0, end_block=99999999):
    """
    Fetch ERC20 token transfers for a specific address.
    """
    params = {
        "chainid": 1,
        "module": "account",
        "action": "tokentx",
        "contractaddress": contract_address,
        "address": address,
        "startblock": start_block,
        "endblock": end_block,
        "page": 1,
        "offset": 100,
        "sort": "desc",
        "apikey": ETHERSCAN_API_KEY
    }

    try:
        response = requests.get(ETHERSCAN_API_V2, params=params, timeout=10)
        data = response.json()

        if data["status"] == "1":
            return data["result"]
        else:
            return []

    except Exception as e:
        print(f"❌ Request failed: {e}")
        return []


def calculate_stablecoin_flow(hours=24):
    """
    Calculate stablecoin inflow to exchanges.
    """
    exchange_addrs = get_exchange_addresses()
    stablecoins = get_stablecoin_addresses()

    print(f"🔍 Analyzing stablecoin flows to {len(exchange_addrs[:2])} exchanges...")
    print(f"⏱️  Time window: Last {hours} hours\n")

    total_inflow_usd = 0
    total_txs = 0

    # Analyze first 2 exchanges, first 2 stablecoins (rate limit friendly)
    for exchange in exchange_addrs[:2]:
        print(f"📍 Exchange: {exchange[:10]}...{exchange[-6:]}")

        for stable_addr, stable_name in list(stablecoins.items())[:2]:
            print(f"   💵 Checking {stable_name}...", end=" ")

            txs = get_token_transfers(stable_addr, exchange)

            if not txs:
                print("No data")
                time.sleep(0.3)
                continue

            # Convert to DataFrame
            df = pd.DataFrame(txs)
            df['timeStamp'] = pd.to_datetime(df['timeStamp'].astype(int), unit='s')

            # Token decimals (USDC/USDT = 6, DAI = 18)
            decimals = 6 if stable_name in ["USDC", "USDT"] else 18
            df['value'] = df['value'].astype(float) / (10 ** decimals)

            # Filter by time window
            cutoff_time = pd.Timestamp.now() - pd.Timedelta(hours=hours)
            df = df[df['timeStamp'] >= cutoff_time]

            # Inflow = transfers TO this exchange
            inflow = df[df['to'].str.lower() == exchange]['value'].sum()

            total_inflow_usd += inflow
            total_txs += len(df)

            print(f"✅ +${inflow:,.0f}")
            time.sleep(0.3)

        print()

    result = {
        'inflow_usd': round(total_inflow_usd, 2),
        'tx_count': total_txs,
        'hours': hours,
        'signal': classify_stable_flow(total_inflow_usd)
    }

    return result


def classify_stable_flow(inflow_usd):
    """
    Classify stablecoin flow.

    Thresholds (initial):
    - Inflow > $1M → Strong buying power
    - Inflow > $500K → Moderate buying power
    - Otherwise → Neutral
    """
    if inflow_usd > 1_000_000:
        return "🟢 STRONG BUYING POWER"
    elif inflow_usd > 500_000:
        return "🟡 MODERATE BUYING POWER"
    else:
        return "⚪ NEUTRAL"


if __name__ == "__main__":
    print("=" * 60)
    print("     SIGNAL #2: STABLECOIN EXCHANGE INFLOW")
    print("=" * 60)
    print()

    result = calculate_stablecoin_flow(hours=24)

    print("=" * 60)
    print("📊 RESULTS:")
    print("=" * 60)
    print(f"  Stablecoin Inflow: ${result['inflow_usd']:>12,.2f}")
    print(f"  Signal:            {result['signal']}")
    print(f"  Transactions:      {result['tx_count']}")
    print("=" * 60)
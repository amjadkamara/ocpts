"""
Signal #1: Exchange ETH Net Flow
Measures pressure by tracking ETH movement in/out of exchanges.
"""

import requests
import pandas as pd
import os
import time
from dotenv import load_dotenv
from .exchange_addresses import get_exchange_addresses

load_dotenv()

ETHERSCAN_API_KEY = os.getenv("ETHERSCAN_API_KEY")
ETHERSCAN_API_V2 = "https://api.etherscan.io/v2/api"


def get_eth_transactions(address, start_block=0, end_block=99999999):
    """
    Fetch ETH transactions for a specific address using Etherscan API V2.
    """
    params = {
        "chainid": 1,  # Ethereum mainnet
        "module": "account",
        "action": "txlist",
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
            error_msg = data.get('message', 'Unknown error')
            result = data.get('result', '')
            print(f"❌ API Error: {error_msg}")
            if result:
                print(f"   Details: {result}")
            return []

    except Exception as e:
        print(f"❌ Request failed: {e}")
        return []


def calculate_net_flow(hours=24):
    """
    Calculate net ETH flow for exchanges over a time window.
    """
    exchange_addrs = get_exchange_addresses()

    print(f"🔍 Analyzing {len(exchange_addrs)} exchange addresses...")
    print(f"⏱️  Time window: Last {hours} hours\n")

    total_inflow = 0
    total_outflow = 0
    total_txs = 0
    successful_exchanges = 0

    # Analyze first 3 exchanges (to respect rate limits)
    for i, exchange in enumerate(exchange_addrs[:3], 1):
        print(f"[{i}/3] Fetching: {exchange[:10]}...{exchange[-6:]}")

        txs = get_eth_transactions(exchange)

        if not txs:
            print(f"   ⚠️  No data received\n")
            time.sleep(0.3)
            continue

        # Convert to DataFrame
        df = pd.DataFrame(txs)
        df['timeStamp'] = pd.to_datetime(df['timeStamp'].astype(int), unit='s')
        df['value'] = df['value'].astype(float) / 1e18

        # Filter by time window
        cutoff_time = pd.Timestamp.now() - pd.Timedelta(hours=hours)
        df = df[df['timeStamp'] >= cutoff_time]

        # Calculate flows
        inflow = df[df['to'].str.lower() == exchange]['value'].sum()
        outflow = df[df['from'].str.lower() == exchange]['value'].sum()

        total_inflow += inflow
        total_outflow += outflow
        total_txs += len(df)
        successful_exchanges += 1

        print(f"   ✅ In: {inflow:.1f} ETH | Out: {outflow:.1f} ETH | Txs: {len(df)}\n")

        time.sleep(0.3)

    net_flow = total_inflow - total_outflow

    result = {
        'inflow_eth': round(total_inflow, 2),
        'outflow_eth': round(total_outflow, 2),
        'net_flow_eth': round(net_flow, 2),
        'tx_count': total_txs,
        'hours': hours,
        'exchanges_analyzed': successful_exchanges,
        'signal': classify_flow(net_flow)
    }

    return result


def classify_flow(net_flow):
    """
    Classify flow into ACCUMULATION / DISTRIBUTION / NEUTRAL
    """
    if net_flow < -500:
        return "🟢 ACCUMULATION"
    elif net_flow > 500:
        return "🔴 DISTRIBUTION"
    else:
        return "⚪ NEUTRAL"


if __name__ == "__main__":
    print("=" * 60)
    print("       SIGNAL #1: EXCHANGE ETH NET FLOW")
    print("=" * 60)
    print()

    result = calculate_net_flow(hours=24)

    if result and result['exchanges_analyzed'] > 0:
        print("=" * 60)
        print("📊 RESULTS:")
        print("=" * 60)
        print(f"  Inflow:   {result['inflow_eth']:>10} ETH")
        print(f"  Outflow:  {result['outflow_eth']:>10} ETH")
        print(f"  Net Flow: {result['net_flow_eth']:>10} ETH")
        print(f"\n  Signal:   {result['signal']}")
        print(f"  Txs:      {result['tx_count']}")
        print(f"  Exchanges: {result['exchanges_analyzed']}")
        print("=" * 60)
    else:
        print("\n❌ Analysis failed. Check API key and connection.")
        print("💡 Verify your API key at: https://etherscan.io/myapikey")
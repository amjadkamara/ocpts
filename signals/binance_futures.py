"""
Binance Futures API wrapper for derivatives data.
No authentication required for public market data.
"""

import requests
import pandas as pd
import time
from datetime import datetime, timedelta

BINANCE_FUTURES_API = "https://fapi.binance.com"


def get_funding_rate(symbol="ETHUSDT"):
    """
    Get current funding rate for a symbol.

    Returns:
        dict with funding rate info
    """
    endpoint = f"{BINANCE_FUTURES_API}/fapi/v1/fundingRate"

    params = {
        "symbol": symbol,
        "limit": 100  # Last 100 funding periods (~33 days at 8h intervals)
    }

    try:
        response = requests.get(endpoint, params=params, timeout=10)
        data = response.json()

        if isinstance(data, list) and len(data) > 0:
            # Convert to DataFrame
            df = pd.DataFrame(data)
            df['fundingTime'] = pd.to_datetime(df['fundingTime'], unit='ms')
            df['fundingRate'] = df['fundingRate'].astype(float) * 100  # Convert to %

            return df
        else:
            print(f"❌ Unexpected API response: {data}")
            return None

    except Exception as e:
        print(f"❌ Error fetching funding rate: {e}")
        return None


def get_open_interest(symbol="ETHUSDT"):
    """
    Get current open interest (total positions open).

    Returns:
        dict with OI data
    """
    endpoint = f"{BINANCE_FUTURES_API}/fapi/v1/openInterest"

    params = {"symbol": symbol}

    try:
        response = requests.get(endpoint, params=params, timeout=10)
        data = response.json()

        if 'openInterest' in data:
            return {
                'open_interest': float(data['openInterest']),
                'symbol': data['symbol'],
                'timestamp': datetime.now()
            }
        else:
            print(f"❌ Unexpected API response: {data}")
            return None

    except Exception as e:
        print(f"❌ Error fetching open interest: {e}")
        return None


def get_open_interest_history(symbol="ETHUSDT", period="5m", limit=288):
    """
    Get historical open interest.

    Args:
        period: 5m, 15m, 30m, 1h, 2h, 4h, 6h, 12h, 1d
        limit: number of data points (288 = 24h at 5m intervals)
    """
    endpoint = f"{BINANCE_FUTURES_API}/futures/data/openInterestHist"

    params = {
        "symbol": symbol,
        "period": period,
        "limit": limit
    }

    try:
        response = requests.get(endpoint, params=params, timeout=10)
        data = response.json()

        if isinstance(data, list) and len(data) > 0:
            df = pd.DataFrame(data)
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df['sumOpenInterest'] = df['sumOpenInterest'].astype(float)
            df['sumOpenInterestValue'] = df['sumOpenInterestValue'].astype(float)

            return df
        else:
            print(f"❌ Unexpected API response: {data}")
            return None

    except Exception as e:
        print(f"❌ Error fetching OI history: {e}")
        return None


if __name__ == "__main__":
    print("=" * 60)
    print("     BINANCE FUTURES API TEST")
    print("=" * 60)
    print()

    # Test funding rate
    print("📊 Fetching Funding Rate History...")
    funding_df = get_funding_rate()

    if funding_df is not None:
        print(f"✅ Retrieved {len(funding_df)} funding periods")
        print(f"\nLast 5 funding rates:")
        print(funding_df[['fundingTime', 'fundingRate']].head())
        print(f"\nCurrent: {funding_df.iloc[0]['fundingRate']:.4f}%")
        print(f"7-day avg: {funding_df.head(21)['fundingRate'].mean():.4f}%")

    print("\n" + "=" * 60)

    # Test open interest
    print("📊 Fetching Open Interest...")
    oi = get_open_interest()

    if oi:
        print(f"✅ Current OI: {oi['open_interest']:,.0f} ETH")

    print("\n" + "=" * 60)

    # Test OI history
    print("📊 Fetching Open Interest History (24h)...")
    oi_hist = get_open_interest_history()

    if oi_hist is not None:
        print(f"✅ Retrieved {len(oi_hist)} data points")

        # Calculate 24h change
        oi_24h_ago = oi_hist.iloc[-1]['sumOpenInterest']
        oi_now = oi_hist.iloc[0]['sumOpenInterest']
        oi_change = ((oi_now - oi_24h_ago) / oi_24h_ago) * 100

        print(f"\n24h ago: {oi_24h_ago:,.0f} ETH")
        print(f"Now: {oi_now:,.0f} ETH")
        print(f"Change: {oi_change:+.2f}%")
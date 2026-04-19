"""
Historical price data fetcher using CCXT.
Fetches ETH/USDT price data from Binance.
"""

import ccxt
import pandas as pd
from datetime import datetime, timedelta


def get_eth_price_at_time(timestamp):
    """
    Get ETH price at a specific timestamp.

    Args:
        timestamp: datetime object or ISO string

    Returns:
        float: ETH price in USDT
    """
    if isinstance(timestamp, str):
        timestamp = pd.to_datetime(timestamp)

    exchange = ccxt.binance()

    try:
        # Get 1-minute candles around the timestamp
        since = int((timestamp - timedelta(minutes=5)).timestamp() * 1000)

        ohlcv = exchange.fetch_ohlcv('ETH/USDT', '1m', since=since, limit=10)

        if not ohlcv:
            return None

        # Convert to DataFrame
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')

        # Find closest price to our timestamp
        df['time_diff'] = abs(df['timestamp'] - timestamp)
        closest = df.loc[df['time_diff'].idxmin()]

        return closest['close']

    except Exception as e:
        print(f"❌ Error fetching price: {e}")
        return None


def get_eth_price_range(start_time, end_time, timeframe='1h'):
    """
    Get ETH price data for a time range.

    Args:
        start_time: datetime object
        end_time: datetime object
        timeframe: '1m', '5m', '15m', '1h', '4h', '1d'

    Returns:
        DataFrame with OHLCV data
    """
    exchange = ccxt.binance()

    try:
        since = int(start_time.timestamp() * 1000)

        all_candles = []

        while True:
            candles = exchange.fetch_ohlcv('ETH/USDT', timeframe, since=since, limit=1000)

            if not candles:
                break

            all_candles.extend(candles)

            # Check if we've reached end_time
            last_timestamp = candles[-1][0]
            if pd.to_datetime(last_timestamp, unit='ms') >= end_time:
                break

            since = last_timestamp + 1

        # Convert to DataFrame
        df = pd.DataFrame(all_candles, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')

        # Filter to exact range
        df = df[(df['timestamp'] >= start_time) & (df['timestamp'] <= end_time)]

        return df

    except Exception as e:
        print(f"❌ Error fetching price range: {e}")
        return None


def get_current_eth_price():
    """Get current ETH/USDT price."""
    exchange = ccxt.binance()

    try:
        ticker = exchange.fetch_ticker('ETH/USDT')
        return ticker['last']
    except Exception as e:
        print(f"❌ Error fetching current price: {e}")
        return None


if __name__ == "__main__":
    print("=" * 60)
    print("PRICE DATA TEST")
    print("=" * 60)
    print()

    # Test current price
    print("📊 Current ETH Price:")
    current = get_current_eth_price()
    if current:
        print(f"   ${current:,.2f}")
    print()

    # Test historical price
    print("📊 Historical Price Test:")
    test_time = datetime.now() - timedelta(hours=24)
    price = get_eth_price_at_time(test_time)
    if price:
        print(f"   24h ago: ${price:,.2f}")
    print()

    # Test price range
    print("📊 Price Range Test (Last 7 days, 1h candles):")
    start = datetime.now() - timedelta(days=7)
    end = datetime.now()
    df = get_eth_price_range(start, end, '1h')

    if df is not None and len(df) > 0:
        print(f"   Retrieved {len(df)} candles")
        print(f"   High: ${df['high'].max():,.2f}")
        print(f"   Low: ${df['low'].min():,.2f}")
        print(f"   Latest: ${df.iloc[-1]['close']:,.2f}")
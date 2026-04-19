"""
Major stablecoin contract addresses on Ethereum.
"""

STABLECOIN_CONTRACTS = {
    "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48": "USDC",
    "0xdAC17F958D2ee523a2206206994597C13D831ec7": "USDT",
    "0x6B175474E89094C44Da98b954EedeAC495271d0F": "DAI",
}

def get_stablecoin_addresses():
    """Returns dict of stablecoin contracts"""
    return {addr.lower(): name for addr, name in STABLECOIN_CONTRACTS.items()}
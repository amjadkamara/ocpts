"""
Known Ethereum exchange deposit addresses.
Source: Public labeling from Etherscan + community data.
"""

EXCHANGE_ADDRESSES = {
    # Binance
    "0x28C6c06298d514Db089934071355E5743bf21d60": "Binance 14",
    "0x21a31Ee1afC51d94C2eFcCAa2092aD1028285549": "Binance 15",

    # Coinbase
    "0x503828976D22510aad0201ac7EC88293211D23Da": "Coinbase 10",
    "0xddfAbCdc4D8FfC6d5beaf154f18B778f892A0740": "Coinbase 3",

    # Kraken
    "0x2910543Af39abA0Cd09dBb2D50200b3E800A63D2": "Kraken 4",
    "0x0A869d79a7052C7f1b55a8EbAbbEa3420F0D1E13": "Kraken 3",

    # Add more as needed
}


def get_exchange_addresses():
    """Returns list of exchange addresses (lowercase for comparison)"""
    return [addr.lower() for addr in EXCHANGE_ADDRESSES.keys()]
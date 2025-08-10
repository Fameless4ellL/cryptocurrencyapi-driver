from abc import ABC, abstractmethod
from datetime import datetime, timezone

import requests
from functools import lru_cache
from web3 import Web3
from web3.types import TxReceipt


class W3Base(ABC):
    url = ""

    @abstractmethod
    def get_actual_date(self, tx: str) -> datetime:
        raise NotImplementedError("Not implemented")


class Bitcoin(W3Base):
    url = "https://blockchain.info/rawtx"

    @lru_cache
    def receipt(self, tx: str) -> dict:
        data = requests.get(f"{self.url}/{tx}", timeout=5)
        return data.json()

    def get_actual_date(self, tx: str) -> datetime:
        _tx = self.receipt(tx)
        return datetime.fromtimestamp(_tx["time"], tz=timezone.utc)

    def get_status(self, tx: str):
        _tx = self.receipt(tx)
        return bool(_tx['block_index'])


class Ethereum(W3Base):
    url = "https://eth.drpc.org"

    def __init__(self):
        self.w3 = Web3(Web3.HTTPProvider(self.url))

    @lru_cache
    def receipt(self, tx: str) -> TxReceipt:
        return self.w3.eth.wait_for_transaction_receipt(tx)

    def get_actual_date(self, tx: str) -> datetime:
        _tx = self.receipt(tx)
        block = self.w3.eth.get_block(_tx['blockNumber'])
        return datetime.fromtimestamp(block["timestamp"], tz=timezone.utc)

    def get_status(self, tx: str) -> str:
        _tx = self.receipt(tx)
        return _tx["status"]


class Tron(Ethereum):
    url = "https://api.trongrid.io/jsonrpc"


class Litecoin(Ethereum):
    url = "https://go.getblock.io/6d0733a55238499fa73639783f19ee42"


class Dogecoin(Ethereum):
    url = "https://go.getblock.io/3c7c28e711814d728754a606a1947ce3"


class Solana(Ethereum):
    url = "https://go.getblock.us/86aac42ad4484f3c813079afc201451c"


class Binance(Ethereum):
    url = "https://bsc-dataseed.binance.org"


Networks = {
    "Bitcoin": Bitcoin,
    "Ethereum": Ethereum,
    "Tron": Tron,
    "Litecoin": Litecoin,
    "Dogecoin": Dogecoin,
    "Solana": Solana,
    "Binance": Binance
}

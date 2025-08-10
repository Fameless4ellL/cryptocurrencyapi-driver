from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from passlib.totp import TOTP
from enum import Enum
from typing import Optional, Literal


@dataclass
class Credentials:
    login: str
    password: str
    totp: Optional[TOTP] = None


@dataclass
class Transaction:
    created: datetime
    address: str
    balance: Decimal
    paid: Decimal
    updated: Optional[datetime] = None
    txid: Optional[str] = None
    meta: Optional[str] = None
    token: str = ""


@dataclass
class IPN:
    created: datetime
    """Отправлено """
    tx_type: Literal["in", "out"]
    """Тип"""
    address: str
    """Адрес"""
    paid: Decimal
    """сумма"""
    txid: str
    """Хэш транзакции"""
    proof: str
    """Кол-во подтверждений"""
    meta: str
    """Метка"""
    response: str
    """Ответ"""
    token: str = ""


@dataclass
class SENDING:
    tx_type: str
    request: int
    created: datetime
    address: str
    paid: Decimal
    updated: datetime
    state: str
    txid: str
    meta: str
    token: str = ""


@dataclass
class Order:
    order_number: str
    order_amount: Decimal
    order_currency: str
    payment_network: str
    amount_in_currency_of_the_payment_method: Decimal
    actually_paid: Decimal
    payment_amount_after_withdrawal_to_usdt: Decimal
    payment_method: Optional[str] = ""


class Tables(str, Enum):
    ADDRESS = ".Addresses"
    ARCHIVE = ".Archive"
    USDT = ".USDT"
    TRACKING = ".Tracking"
    RECEIPT = ".Receipt"
    SENDING = ".Sendings"
    TRANSACTION = ".Transactions"
    IPN = ".Notifications"


headers = {
    "Создан": "created",
    "Отправлено": "created",
    "Запуск": "created",
    "Заявка": "request",
    "Плательщик\xa0→\xa0Получатель": "address",
    "Тип": "tx_type",
    "Сумма": "paid",
    "Адрес": "address",
    "Токен": "token",
    "Баланс": "balance",
    "Поступление": "paid",
    "Обработано": "updated",
    "Обработана": "updated",
    "Статус": "state",
    "Подтв.": "proof",
    "Ответ": "response",
    "Хеш транзакции (txid)": "txid",
    "Хеш последней транзакции (txid): поступление\xa0→\xa0пересылка":  "txid",
    "Метка": "meta",
}

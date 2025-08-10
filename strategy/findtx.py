import asyncio
import logging

from aiogram import Bot
from aiogram.types import ReactionTypeEmoji, Message

from data_structure import Order
from parse import TransactionTable, IPNTable, PlayParse
from strategy.base import Strategy
from strategy.check import FindOnListOfSending, CheckBalanceOnListOfAddress
from strategy.exceptions import LoginRequired

logging.basicConfig(
    format="%(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class FindOnListOfAddresses(Strategy):

    async def run(self) -> None:
        self.obj.table = TransactionTable()
        txs = await self.obj.get_page()
        if not txs:
            raise LoginRequired()

        tx = next(filter(lambda x: x.paid == self.order.actually_paid, txs), None)
        if not tx:
            logger.warning(f"Message text: {self.message.text}")
            return

        logger.info(f"Order: {self.order.order_number} | ")

        await asyncio.gather(
            self.check_30_minutes(tx),
            self.check_status(tx),
        )

        return tx


class FindOnListOfIPN(Strategy):
    async def run(self) -> None:
        self.obj.table = IPNTable()
        txs = await self.obj.get_page()
        if not txs:
            raise LoginRequired()

        await self.obj.driver.page.get_by_role("textbox", name="Сумма").fill(str(self.obj.paid))
        await self.obj.driver.page.get_by_role("button", name="Отфильтровать").click()

        txs = await self.obj.get_page()
        await self.obj.driver.page.get_by_role("button", name="Сбросить фильтр").click()

        tx = next(filter(lambda x: x.paid == self.order.actually_paid, txs), None)
        if not tx:
            logger.warning(f"Message text: {self.message.text}")
            return

        logger.info(f"Order: {self.order.order_number} | ")

        await asyncio.gather(
            self.check_30_minutes(tx),
            self.check_status(tx),
        )

        return tx


class FindTx(Strategy):
    variants = [
        FindOnListOfAddresses,
        FindOnListOfIPN
    ]

    def __init__(self, obj: PlayParse, bot: Bot, message: Message, order: Order):
        super().__init__(obj, bot, message, order)

    async def run(self) -> None:
        for variant in self.variants:
            if tx := await variant(**vars(self)).run():
                return tx


class IsThereProblemOnTransactions(Strategy):
    variants = [
        FindOnListOfSending,
        # CheckBalanceOnListOfAddress
    ]

    def __init__(self, obj: PlayParse, bot: Bot, message: Message, order: Order):
        super().__init__(obj, bot, message, order)

    async def run(self) -> None:
        for variant in self.variants:
            await variant(**vars(self)).run()

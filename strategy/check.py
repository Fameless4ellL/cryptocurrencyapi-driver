import logging

from data_structure import SENDING
from parse import SendingTable, TransactionTable
from strategy.exceptions import LoginRequired
from strategy.base import Strategy


logging.basicConfig(
    format="%(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class FindOnListOfSending(Strategy):
    async def run(self) -> None:
        self.obj.table = SendingTable()
        txs: list[SENDING] = await self.obj.get_page()
        if not txs:
            raise LoginRequired()

        txs = list(filter(lambda x: x.state != "Подтверждено", txs))
        if txs:
            text = (
                "\n".join(
                    f"{tx.request}. {tx.paid} - {tx.state}" for i, tx in enumerate(txs)
                )
            )

            await self.message.reply(f"transactions not confirmed:\n{text}")


class CheckBalanceOnListOfAddress(Strategy):
    async def run(self) -> None:
        self.obj.table = TransactionTable()

        txs = await self.obj.get_page()
        if not txs:
            raise LoginRequired()

        buttons = await self.obj.driver.page.locator('//table/tbody/a[href="#"]').all()
        for button in buttons:
            await button.click()

        txs = await self.obj.get_page()

        _ = filter(lambda x: x.balance >= 0, txs)

        if txs:
            text = (
                "\n".join(
                    f"{tx.address}. {tx.balance}" for i, tx in enumerate(txs)
                )
            )
            await self.message.reply(f"transactions:\n{text}")

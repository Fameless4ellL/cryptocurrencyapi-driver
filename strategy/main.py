from aiogram import Bot
from aiogram.types import Message, BufferedInputFile

from data_structure import Order
from parse import PlayParse
from strategy.base import Strategy
from strategy.exceptions import LoginRequired
from strategy.findtx import FindTx, IsThereProblemOnTransactions


class Main(Strategy):
    variants = [
        IsThereProblemOnTransactions,
        FindTx
    ]

    def __init__(self, obj: PlayParse, bot: Bot, message: Message, order: Order):
        super().__init__(obj, bot, message, order)

    async def run(self) -> None:
        self.obj.web3 = self.order.payment_network
        self.obj.paid = self.order.actually_paid

        try:
            for variant in self.variants:
                if tx := await variant(**vars(self)).run():
                    return tx

        except LoginRequired:
            file = await self.obj.login()
            await self.bot.send_photo(
                self.message.chat.id,
                photo=BufferedInputFile(file, filename="screenshot.png")
            )
            return

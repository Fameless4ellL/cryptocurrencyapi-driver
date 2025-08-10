import asyncio
import logging
from abc import ABC, ABCMeta
from functools import wraps

from aiogram import Bot
from aiogram.types import Message, ReactionTypeEmoji

from data_structure import Order
from parse import PlayParse


logging.basicConfig(
    format="%(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class LoggingMeta(ABCMeta):
    def __new__(mcs, name, bases, namespace):
        for attr_name, attr_value in namespace.items():
            if callable(attr_value) and not attr_name.startswith("_"):
                namespace[attr_name] = mcs._wrap_with_logging(attr_name, attr_value)
        return super().__new__(mcs, name, bases, namespace)

    @staticmethod
    def _wrap_with_logging(name, func):
        @wraps(func)
        async def async_wrapper(self, *args, **kwargs):
            logger.info(
                f"[{self.__class__.__name__}] Calling async method: {name} args={args} kwargs={kwargs}",
                exc_info=False
            )
            result = await func(self, *args, **kwargs)
            logger.info(
                f"[{self.__class__.__name__}] Method {name} returned: {result}",
                exc_info=False
            )
            return result

        @wraps(func)
        def sync_wrapper(self, *args, **kwargs):
            logger.info(
                f"[{self.__class__.__name__}] Calling method: {name} args={args} kwargs={kwargs}",
                exc_info=False
            )
            result = func(self, *args, **kwargs)
            logger.info(
                f"[{self.__class__.__name__}] Method {name} returned: {result}",
                exc_info=False
            )
            return result

        return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper


class Strategy(ABC, metaclass=LoggingMeta):
    def __init__(
        self,
        obj: PlayParse,
        bot: Bot,
        message: Message,
        order: Order
    ):
        self.obj = obj
        self.order = order
        self.bot = bot
        self.message = message

    async def run(self) -> None:
        raise NotImplementedError

    async def check_30_minutes(self, tx):
        diff, date = self.obj.is_longer_than_30_minutes(tx)
        if diff > 30:
            await self.message.reply(str(diff))

        logger.info(
            f"Time diff between {tx.created} and {date}: {diff} | "
        )

        return diff, date

    async def check_status(self, tx):
        status = self.obj.status(tx)
        logger.info(f"Transaction status: {status}")
        await self.message.react(reaction=[ReactionTypeEmoji(emoji="👍")])
        return status

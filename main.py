import asyncio
import logging
import re
from decimal import Decimal, InvalidOperation
from os import getenv

from aiogram import Bot, Dispatcher
from dotenv import load_dotenv
from aiogram.filters import Command
from aiogram.types import Message
from passlib.totp import TOTP
from playwright.async_api import async_playwright

from data_structure import Credentials, Order
from driver import PlayDriver
from parse import PlayParse
from strategy import Main

logging.basicConfig(
    format='[%(levelname) %(asctime)s] %(name)s: %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

load_dotenv()

dp = Dispatcher()
bot = Bot(token=getenv("BOT_TOKEN"))

credentials = {
    'asia': Credentials(
        login=getenv("ASIA_LOGIN"),
        password=getenv("ASIA_PASSWORD"),
        totp=TOTP(
            key=getenv("ASIA_TOTP_KEY"),
            digits=6,
            issuer="bezlimitd3@new.cryptocurrencyapi.net",
            alg="sha1"
        )
    ),
    'default': Credentials(
        login=getenv("DEFAULT_LOGIN"),
        password=getenv("DEFAULT_PASSWORD"),
        totp=None
    ),
}

background_tasks = set()
_obj_result = {}


async def obj() -> dict[str, PlayParse]:
    global _obj_result
    if not _obj_result:
        playwright = await async_playwright().start()
        browser = await playwright.chromium.launch(channel='chromium', headless=False)

        default = await browser.new_context()
        page = await default.new_page()

        _obj_result['default'] = PlayParse(
            driver=PlayDriver(
                playwright,
                browser,
                default,
                page
            ),
            credentials=credentials['default'],
        )

        asia = await browser.new_context()
        page = await asia.new_page()

        _obj_result['asia'] = PlayParse(
            driver=PlayDriver(
                playwright,
                browser,
                asia,
                page
            ),
            credentials=credentials['asia'],
        )

    return _obj_result


async def main() -> None:
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


@dp.message(Command("confirm"))
async def handler_confirm(message: Message) -> None:
    *_, context, args = message.text.split(" ", maxsplit=2)
    _obj = (await obj())[context]

    await _obj.confirm(str(args).strip())
    await message.answer("Successfully")


@dp.message()
async def get_message(message: Message) -> None:
    _obj = await obj()

    pattern = r"^(?:🟢 )?(.*?)[:：] (.+)$"
    parsed = {}

    for line in message.text.strip().splitlines():
        match = re.match(pattern, line.strip())
        if match:
            key, value = match.groups()
            key = key.strip().lower().replace(" ", "_")
            value = value.strip()

            # Try numeric conversion if possible
            try:
                value = Decimal(value)
            except (ValueError, InvalidOperation):
                pass
            except Exception as e:
                logger.error(f"Error converting value '{value}' for key '{key}': {e}")

            # Handle split for payment_method
            if key == "payment_method" and "," in value:
                _list = list(map(str.strip, value.split(",")))
                if len(_list) < 3:
                    _list = [""] + _list

                method, _, network = _list

                parsed["payment_method"] = method
                network, *_ = network.split(" ")
                if network == 'The':
                    network = "Dogecoin"
                parsed["payment_network"] = network
                continue

            parsed[key] = value

    if not parsed:
        return

    while background_tasks:
        await asyncio.sleep(0.3)

    order = Order(**parsed)

    tasks = [
        asyncio.create_task(Main(
            obj=context,
            bot=bot,
            message=message,
            order=order
        ).run())
        for context in _obj.values()
    ]

    for task in tasks:
        background_tasks.add(task)
        task.add_done_callback(background_tasks.discard)

    await asyncio.gather(*tasks)

    tx = next(filter(lambda x: x is not None, tasks), None)
    if not tx:
        await message.answer("No transactions found")


if __name__ == '__main__':
    asyncio.run(main())

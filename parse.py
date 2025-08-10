import time
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Optional, Union

from lxml import html
from selenium.common import TimeoutException

from data_structure import (
    Credentials,
    Transaction,
    Tables,
    IPN,
    headers, SENDING
)
from driver import SeleniumDriver, PlayDriver
from w3 import Bitcoin, Ethereum, Tron, Networks

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as ec
from playwright.async_api import expect


class Table(ABC):
    table = object
    path = None

    @abstractmethod
    def get_table(self, ths, rows) -> table:
        raise NotImplementedError


class TransactionTable(Table):
    table = Transaction
    path = Tables.ADDRESS

    def get_table(self, ths=None, rows=None) -> list[table]:
        if rows is None:
            rows = []

        data = []
        for row in rows:
            data.append(self._get_table(ths, row))

        return data

    def _get_table(self, header, row) -> table:
        data = {}
        schema = {
            index: headers[th.text_content().strip()]
            for index, th in enumerate(header)
        }

        cells = row.xpath('./td')
        for index, cell in enumerate(cells):
            link = cell.xpath('.//a[@data-copytext]')
            if link:
                value = link[0].get('data-copytext')
            else:
                value = cell.text_content().strip()

            attr = schema[index]

            if attr in {'created', 'updated'} and value:
                value, *_ = value.split('\n')
                value = datetime.strptime(value, "%d.%m.%y, %H:%M")
                value = value.replace(tzinfo=timezone.utc)

            if attr in {'balance', 'paid'} and value:
                value = value.split('/')[-1]
                try:
                    value = Decimal(value)
                except (ValueError, InvalidOperation):
                    value = Decimal("0")
                except Exception as e:
                    print(f"Error converting value to Decimal: {e}")
                    value = Decimal("0")

            data[attr] = value
        return self.table(**data)


class IPNTable(TransactionTable):
    table = IPN
    path = Tables.IPN

    def get_table(self, ths=None, rows=None) -> list[table]:
        return super().get_table(ths, rows)


class SendingTable(TransactionTable):
    table = SENDING
    path = Tables.SENDING

    def get_table(self, ths=None, rows=None) -> list[table]:
        return super().get_table(ths, rows)


class Parse:
    def __init__(
        self,
        driver: SeleniumDriver,
        credentials: Credentials,
    ):
        self._network = None
        self.driver = driver
        self.credentials = credentials
        self._paid = None
        self.table = None
        self.base_url = "https://new.cryptocurrencyapi.net/"
        self._web3: Union[Ethereum, Bitcoin, Tron, None] = None

    @property
    def web3(self):
        return self._web3

    @web3.setter
    def web3(self, network: Optional[str] = None):
        self._network = network
        self._web3 = Networks.get(network)()

    @property
    def paid(self) -> Decimal:
        return self._paid

    @paid.setter
    def paid(self, paid: str):
        self._paid = paid

    def login(self):
        self.driver.get(self.base_url)

        self.driver.wait.until(
            ec.visibility_of_element_located(
                (By.CSS_SELECTOR, "a.nav-item.nav-link")
            )
        )
        self.driver.driver.execute_script(
            "return core.modal.show('account::login', { url: 'dashboard'});"
        )

        self.driver.wait.until(
            ec.visibility_of_element_located(
                (By.ID, "modal-window-container_form-Login")
            )
        )

        _ = (
            self.driver
            .find_element(By.ID, "modal-window-container_form-Login")
            .send_keys(self.credentials.login)
        )
        _ = (
            self.driver
            .find_element(By.ID, "modal-window-container_form-Password")
            .send_keys(self.credentials.password)
        )

        return self.driver.driver.get_screenshot_as_png()

    def confirm(self, code: str):
        self.driver.find_element(By.CSS_SELECTOR, ".form-group:nth-child(1)").click()
        _ = (
            self.driver
            .find_element(By.ID, "modal-window-container_form-captcha")
            .send_keys(code)
        )
        _ = (
            self.driver
            .find_element(By.CSS_SELECTOR, ".modal-footer > .btn")
            .click()
        )

    def is_logged_in(self) -> bool:
        try:
            self.driver.wait.until(
                ec.visibility_of_element_located(
                    (By.TAG_NAME, "table")
                )
            )
        except TimeoutException:
            return False
        return True

    def get_page(self):
        self.driver.get(f"{self.base_url}chain/{self._network.lower()}/{self.table.path.value}")
        status = self.is_logged_in()
        if not status:
            return

        data = self.driver.driver.page_source
        tree = html.fromstring(data)

        rows = tree.xpath('//table/tbody/tr')

        return self.table.get_table(rows)

    def is_longer_than_30_minutes(self, tx: Transaction) -> tuple:
        date = self.web3.get_actual_date(tx.txid)
        diff_minutes = abs((tx.created - date).total_seconds()) / 60
        return diff_minutes, date

    def status(self, tx: Transaction) -> Union[bool, int]:
        return self.web3.get_status(tx.txid)


class PlayParse(Parse):
    def __init__(self, driver: PlayDriver, credentials: Credentials):
        super().__init__(driver, credentials)
        self.driver = driver

    async def login(self):
        await self.driver.get(self.base_url)
        await self.driver.page.get_by_role("link", name="Вход").click()
        await self.driver.page.get_by_role("textbox", name="Логин").fill(self.credentials.login)
        await self.driver.page.get_by_role("textbox", name="Пароль").fill(self.credentials.password)
        return await self.driver.page.get_by_role("img").screenshot()

    async def confirm(self, code: str):
        await self.driver.page.locator("#modal-window-container_form-captcha").fill(code)
        await self.driver.page.get_by_role("button", name="Войти").click()
        if await self.is_2fa() and self.credentials.totp:
            await self.login_2fa(self.credentials.totp.generate(time=time.time() + 30).token)

    async def login_2fa(self, code: str):
        await self.driver.page.locator("#modal-window-container_form-Code").fill(code)
        await self.driver.page.get_by_role("button", name="Продолжить").click()

    async def is_logged_in(self) -> bool:
        try:
            await expect(self.driver.page.get_by_role("table")).to_be_visible(timeout=5000)
        except AssertionError:
            return False
        return True

    async def is_2fa(self) -> bool:
        try:
            await expect(self.driver.page.locator('#modal-window-container_form-Code')).to_be_visible(timeout=5000)
        except AssertionError:
            return False
        return True

    async def get_page(self) -> Union[list[Union[TransactionTable, IPNTable, SendingTable]], None]:
        print(f"{self.base_url}chain/{self._network.lower()}/{self.table.path.value}")
        await self.driver.get(f"{self.base_url}chain/{self._network.lower()}/{self.table.path.value}")
        status = await self.is_logged_in()
        if not status:
            return

        data = await self.driver.page.content()
        tree = html.fromstring(data)

        headers = tree.xpath('//table/thead/tr/th')
        rows = tree.xpath('//table/tbody/tr')
        return self.table.get_table(headers, rows)

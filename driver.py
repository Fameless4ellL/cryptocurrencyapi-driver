from typing import Optional

from playwright.async_api import Page, BrowserContext, Browser, Playwright
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.wait import WebDriverWait


class SeleniumDriver:

    def __init__(self):
        firefox_options = webdriver.FirefoxOptions()

        firefox_options.add_argument('--headless')
        firefox_options.add_argument('--no-sandbox')
        firefox_options.add_argument('--disable-dev-shm-usage')
        firefox_options.add_argument("--disable-gpu")
        firefox_options.add_argument("--disable-extensions")
        firefox_options.add_argument("--display=:1")
        _driver = webdriver.Firefox(options=firefox_options)
        self.driver = _driver
        self.wait = WebDriverWait(
            self.driver,
            timeout=15,
        )

    def get(self, url: str):
        self.driver.get(url)

    def find_element(self, by=By.ID, value: Optional[str] = None) -> WebElement:
        return self.driver.find_element(by, value)


class PlayDriver:
    def __init__(
        self,
        playwright: Playwright,
        browser: Browser,
        context: BrowserContext,
        page: Page
    ):
        self.playwright: Playwright = playwright
        self.browser: Browser = browser
        self.context: BrowserContext = context
        self.page: Page = page

    async def get(self, url: str):
        return await self.page.goto(url, wait_until='load')

    async def close(self):
        await self.context.close()
        await self.browser.close()
        await self.playwright.stop()

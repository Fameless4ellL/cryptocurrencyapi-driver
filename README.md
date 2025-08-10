# Cryptocurrency Transaction Bot

This project is a cryptocurrency transaction bot built using Python.
It integrates with various blockchain networks and provides functionalities for transaction management, confirmation, and issue detection.

The Main case is to automate the process of checking transaction statuses, handling confirmations, and managing issues related to cryptocurrency transactions.
Based on my routine work, I developed this bot to streamline the process of monitoring and managing cryptocurrency transactions across multiple blockchain networks.

## Features

- **Telegram Bot Integration**: Uses the Aiogram library to interact with users via Telegram.
- **Blockchain Support**: Supports multiple blockchain networks like Bitcoin, Ethereum, Tron, and more.
- **Transaction Management**: Handles transaction confirmation, balance checks, and issue detection.
- **Playwright and Selenium**: Utilizes Playwright and Selenium for web automation.
- **Two-Factor Authentication (2FA)**: Supports 2FA for secure login.

## Project Structure

- **`main.py`**: Entry point of the application. Handles bot initialization and message processing.
- **`strategy/`**: Contains various strategies for transaction handling and issue detection.
- **`parse.py`**: Defines parsing logic for transaction tables and other data.
- **`driver.py`**: Implements Selenium and Playwright drivers for web automation.
- **`w3.py`**: Provides blockchain-specific implementations for transaction status and date retrieval.
- **`.env`**: Stores environment variables like bot token and credentials.

## Prerequisites

- Python 3.13 or higher
- A Telegram bot token (obtainable via [BotFather](https://core.telegram.org/bots#botfather))
- Blockchain API access (e.g., Ethereum, Bitcoin, Tron, etc.)
- Web browsers (e.g., Chromium) for Playwright

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd <repository-folder>
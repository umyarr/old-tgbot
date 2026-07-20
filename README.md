[English](README.md) · [Русский](translations/ru/README.md) · [中文](translations/zh/README.md)

# Old TG Bot

An archived Telegram bot for collecting participant photos and documents with simple administrator review and export tools.

## Capabilities

- Associates uploads with participant names
- Accepts photos and documents
- Stores timestamped files locally
- Lists collected files for administrators
- Exports all uploads as a ZIP archive
- Supports controlled cleanup of stored files

## Stack

`Python` · `python-telegram-bot` · local filesystem storage

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
python bot.py
```

Required environment variables:

- `BOT_TOKEN`
- `ADMIN_IDS` — comma-separated Telegram user IDs

## Archive status

This is a cleaned, publishable snapshot of an earlier production bot. Runtime uploads, exports, user data, and secrets are intentionally excluded from Git.

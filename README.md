# Old TG Bot

Simple Telegram bot for collecting photos and files from participants.

## What it does

- asks a user to set their name with `/setname`
- accepts photos and documents
- saves files locally with a timestamped filename
- lets an admin:
  - view uploaded files with `/listfiles`
  - export all uploads as a zip archive with `/export`
  - clear uploads with `/clear`

## Stack

- Python
- `python-telegram-bot`
- local filesystem storage

## Environment

Create `.env` from `.env.example`.

Required variables:

- `BOT_TOKEN`
- `ADMIN_IDS` as comma-separated Telegram user ids

## Notes

- `uploads/`, `exports/`, and `users.json` are intentionally excluded from git
- this repo is a cleaned-up archive version of the original server bot

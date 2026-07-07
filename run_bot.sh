#!/bin/bash

set -euo pipefail

cd /opt/tg-bot || exit 1
/usr/bin/python3 bot.py

#!/usr/bin/env bash
set -e
python3 -m venv .venv && source .venv/bin/activate
pip install -q -r requirements.txt
if [ ! -f .env ]; then
    echo "Первый запуск — настроим бота."
    python setup.py
fi
python bot.py
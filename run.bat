@echo off
python -m venv .venv
call .venv\Scripts\activate
pip install -q -r requirements.txt
if not exist .env python setup.py
python bot.py
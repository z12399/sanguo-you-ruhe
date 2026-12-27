@echo off
chcp 65001 >nul
cd /d "%~dp0"
title 探地牢助手（這個視窗不要關）
python -X utf8 server.py
if errorlevel 1 pause

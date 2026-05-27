@echo off
:: Força o Windows a usar a página de código UTF-8
chcp 65001 > nul
:: Define a variável de sistema para o Python usar UTF-8 na saída
set PYTHONIOENCODING=utf-8
python main.py
pause
@echo off
chcp 65001 >nul
title Phantom GSM - Compilador
color 0B
cls

echo.
echo ============================================
echo   PHANTOM GSM - Compilando para Windows
echo ============================================
echo.

echo [1/5] Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERRO: Python nao encontrado!
    echo Instale Python 3.11+ de https://www.python.org/downloads/
    echo Marque "Add Python to PATH" durante a instalacao
    pause
    exit /b 1
)
echo OK - Python encontrado

echo.
echo [2/5] Instalando dependencias...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo ERRO ao instalar dependencias
    pause
    exit /b 1
)
echo OK - Dependencias instaladas

echo.
echo [3/5] Limpando compilacoes anteriores...
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build
if exist __pycache__ rmdir /s /q __pycache__
if exist src\__pycache__ rmdir /s /q src\__pycache__
if exist *.spec del /q *.spec
echo OK - Limpeza concluida

echo.
echo [4/5] Compilando Painel_GMS.exe...
pyinstaller --onefile --windowed --name "Painel_GMS" --icon="assets\phantom_icon.ico" --hidden-import flask --hidden-import flask_cors --hidden-import werkzeug --hidden-import PIL --hidden-import requests --hidden-import PyQt5 --hidden-import PyQt5.QtWidgets --hidden-import PyQt5.QtCore --hidden-import PyQt5.QtGui --hidden-import PyQt5.QtMultimedia --hidden-import PyQt5.QtMultimediaWidgets src\painel.py
if errorlevel 1 (
    echo ERRO ao compilar Painel_GMS.exe
    pause
    exit /b 1
)
echo OK - Painel_GMS.exe compilado

echo.
echo [5/5] Compilando Cliente_GMS.exe...
pyinstaller --onefile --windowed --name "Cliente_GMS" --icon="assets\phantom_icon.ico" --hidden-import flask --hidden-import flask_cors --hidden-import werkzeug --hidden-import PIL --hidden-import requests --hidden-import PyQt5 --hidden-import PyQt5.QtWidgets --hidden-import PyQt5.QtCore --hidden-import PyQt5.QtGui --hidden-import PyQt5.QtMultimedia --hidden-import PyQt5.QtMultimediaWidgets src\cliente.py
if errorlevel 1 (
    echo ERRO ao compilar Cliente_GMS.exe
    pause
    exit /b 1
)
echo OK - Cliente_GMS.exe compilado

echo.
mkdir dist\uploads 2>nul
echo.
echo ============================================
echo   COMPILACAO CONCLUIDA COM SUCESSO!
echo ============================================
echo.
echo Arquivos gerados em: dist\
echo   - Painel_GMS.exe  (seu painel de controle)
echo   - Cliente_GMS.exe (executar no PC do cliente)
echo.
echo Credenciais de acesso:
echo   Usuario: phantom
echo   Senha:   Alice2026
echo.
pause
@echo off
SETLOCAL EnableDelayedExpansion
color 0A

:: Change to the script's directory
cd /d "%~dp0"

:MENU
cls
echo.
echo  ========================================================================
echo                Rio ^& Sa Telecomunicaciones
echo            GENERADOR DE STICKERS PARA MODEMS - WINDOWS 11
echo  ========================================================================
echo.
echo  Seleccione una opcion:
echo.
echo  [1] PRIMERA VEZ - Instalar dependencias y ejecutar
echo  [2] USO NORMAL  - Ejecutar aplicacion (ya instalado)
echo  [3] REINSTALAR  - Reinstalar todas las dependencias
echo  [4] SALIR
echo.
echo  ========================================================================
echo.

set /p choice="  Ingrese su opcion (1-4): "

if "%choice%"=="1" goto INSTALL
if "%choice%"=="2" goto RUN
if "%choice%"=="3" goto REINSTALL
if "%choice%"=="4" goto EXIT
goto MENU

:INSTALL
cls
echo.
echo  ========================================================================
echo   INSTALACION DE DEPENDENCIAS
echo  ========================================================================
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    color 0C
    echo  [ERROR] Python no esta instalado o no esta en PATH
    echo.
    echo  Por favor instale Python desde: https://www.python.org/downloads/
    echo  IMPORTANTE: Marque la opcion "Add Python to PATH" durante la instalacion
    echo.
    pause
    goto MENU
)

echo  [OK] Python detectado
python --version
echo.

:: Install packages
echo  Instalando paquetes necesarios...
echo.

echo  [1/3] Instalando qrcode...
python -m pip install --upgrade qrcode[pil] --quiet
if %errorlevel% equ 0 (
    echo  [OK] qrcode instalado
) else (
    color 0C
    echo  [ERROR] Fallo al instalar qrcode
    pause
    goto MENU
)

echo  [2/3] Instalando reportlab...
python -m pip install --upgrade reportlab --quiet
if %errorlevel% equ 0 (
    echo  [OK] reportlab instalado
) else (
    color 0C
    echo  [ERROR] Fallo al instalar reportlab
    pause
    goto MENU
)

echo  [3/3] Instalando Pillow...
python -m pip install --upgrade Pillow --quiet
if %errorlevel% equ 0 (
    echo  [OK] Pillow instalado
) else (
    color 0C
    echo  [ERROR] Fallo al instalar Pillow
    pause
    goto MENU
)

echo.
color 0A
echo  ========================================================================
echo   INSTALACION COMPLETADA CON EXITO!
echo  ========================================================================
echo.
echo  Presione cualquier tecla para ejecutar la aplicacion...
pause >nul

goto RUN

:REINSTALL
cls
echo.
echo  ========================================================================
echo   REINSTALANDO DEPENDENCIAS
echo  ========================================================================
echo.

python -m pip uninstall -y qrcode reportlab Pillow 2>nul
goto INSTALL

:RUN
cls
echo.
echo  ========================================================================
echo   EJECUTANDO GENERADOR DE STICKERS
echo  ========================================================================
echo.

:: Check if file exists
if not exist "modem_sticker_generator.py" (
    color 0C
    echo  [ERROR] No se encuentra modem_sticker_generator.py
    echo  Asegurese de que este archivo este en la misma carpeta
    echo.
    pause
    goto MENU
)

python modem_sticker_generator.py

if %errorlevel% neq 0 (
    color 0C
    echo.
    echo  ========================================================================
    echo   ERROR AL EJECUTAR LA APLICACION
    echo  ========================================================================
    echo.
    echo  Si es la primera vez, use la opcion [1] para instalar dependencias
    echo.
    pause
)

goto MENU

:EXIT
cls
echo.
echo  Saliendo...
timeout /t 1 >nul
exit
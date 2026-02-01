#!/bin/bash
# Generador de Stickers para Módems - Rio&Sa Telecomunicaciones
# Launcher script for Linux

clear
echo "============================================"
echo "  Generador de Stickers para Módems"
echo "  Rio&Sa Telecomunicaciones"
echo "============================================"
echo ""
echo "Iniciando aplicación..."
echo ""

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if Python3 is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 no está instalado."
    echo ""
    echo "Por favor instala Python3:"
    echo "  Ubuntu/Debian: sudo apt install python3"
    echo "  Fedora: sudo dnf install python3"
    echo "  Arch: sudo pacman -S python"
    echo ""
    read -p "Presiona Enter para cerrar..."
    exit 1
fi

# Check if dependencies are installed
python3 -c "import qrcode, reportlab" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Instalando dependencias necesarias..."
    echo ""
    if pip3 install qrcode[pil] reportlab Pillow --user 2>/dev/null; then
        echo "✓ Dependencias instaladas correctamente"
    elif pip3 install qrcode[pil] reportlab Pillow --break-system-packages 2>/dev/null; then
        echo "✓ Dependencias instaladas correctamente"
    else
        echo "⚠ No se pudieron instalar automáticamente las dependencias."
        echo ""
        echo "Por favor instálalas manualmente:"
        echo "  sudo apt install python3-qrcode python3-reportlab python3-pil"
        echo "O:"
        echo "  pip3 install qrcode[pil] reportlab Pillow --break-system-packages"
        echo ""
        read -p "Presiona Enter para cerrar..."
        exit 1
    fi
    echo ""
fi

# Check if modem_sticker_cli.py exists
if [ ! -f "modem_sticker_cli.py" ]; then
    echo "ERROR: No se encontró el archivo modem_sticker_cli.py"
    echo "Asegúrate de tener todos los archivos en esta carpeta."
    echo ""
    read -p "Presiona Enter para cerrar..."
    exit 1
fi

# Try to run GUI version first (if tkinter is available AND file exists)
if [ -f "modem_sticker_generator.py" ]; then
    python3 -c "import tkinter" 2>/dev/null
    if [ $? -eq 0 ]; then
        echo "Abriendo interfaz gráfica..."
        python3 modem_sticker_generator.py
        EXIT_CODE=$?
        
        # Check exit status
        if [ $EXIT_CODE -eq 0 ]; then
            echo ""
            echo "============================================"
            echo "  Proceso completado exitosamente"
            echo "============================================"
        else
            echo ""
            echo "ERROR: Hubo un problema al ejecutar la aplicación."
            echo ""
        fi
        
        echo ""
        read -p "Presiona Enter para cerrar..."
        exit $EXIT_CODE
    fi
fi

# If no GUI available or no GUI file, use CLI version with interactive menu
    echo "Usando versión de línea de comandos..."
    echo ""
    if [ -f "modem_sticker_generator.py" ]; then
        echo "Nota: Para usar la interfaz gráfica, instala tkinter:"
        echo "  sudo apt install python3-tk"
        echo ""
    fi
    echo ""
    
    # Interactive CLI menu
    echo -n "¿Cuántos stickers deseas generar? [default: 5]: "
    read num_stickers
    num_stickers=${num_stickers:-5}
    
    echo -n "¿Longitud de contraseña? (4-16) [default: 8]: "
    read pass_length
    pass_length=${pass_length:-8}
    
    echo -n "¿Número inicial para SSID? [default: 1000]: "
    read start_num
    start_num=${start_num:-1000}
    
    echo ""
    echo "Generando $num_stickers stickers..."
    echo ""
    
python3 modem_sticker_cli.py -n $num_stickers -l $pass_length -s $start_num
EXIT_CODE=$?

# Check exit status
if [ $EXIT_CODE -eq 0 ]; then
    echo ""
    echo "============================================"
    echo "  Proceso completado exitosamente"
    echo "============================================"
else
    echo ""
    echo "ERROR: Hubo un problema al ejecutar la aplicación."
    echo ""
fi

echo ""
read -p "Presiona Enter para cerrar..."
exit $EXIT_CODE

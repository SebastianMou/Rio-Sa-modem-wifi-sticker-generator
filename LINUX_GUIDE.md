# Linux CLI Version - Quick Guide
## Generador de Stickers para Módems

Esta es la versión de línea de comandos, perfecta para servidores Linux o usuarios avanzados.

---

## 🚀 Instalación en Linux

```bash
# 1. Instalar dependencias del sistema (Ubuntu/Debian)
sudo apt update
sudo apt install python3 python3-pip

# 2. Instalar bibliotecas Python
pip3 install qrcode[pil] reportlab Pillow

# 3. Hacer ejecutable el script
chmod +x modem_sticker_cli.py
```

---

## 📖 Uso Básico

### Generar 1 sticker (configuración por defecto)
```bash
python3 modem_sticker_cli.py
```

### Generar 5 stickers
```bash
python3 modem_sticker_cli.py -n 5
```

### Generar 10 stickers con contraseñas de 12 caracteres
```bash
python3 modem_sticker_cli.py -n 10 -l 12
```

### Generar 20 stickers comenzando desde el número 2000
```bash
python3 modem_sticker_cli.py -n 20 -s 2000
```

### Guardar con nombre personalizado
```bash
python3 modem_sticker_cli.py -n 5 -o mis_stickers.pdf
```

---

## 🔧 Opciones Disponibles

| Opción | Descripción | Default |
|--------|-------------|---------|
| `-n N` | Número de stickers a generar | 1 |
| `-l N` | Longitud de la contraseña (4-16) | 8 |
| `-s N` | Número inicial para SSID | 1000 |
| `-o FILE` | Nombre del archivo de salida | auto |
| `--no-sequential` | Usar números aleatorios | secuencial |
| `--no-upper` | Sin mayúsculas en contraseña | incluidas |
| `--no-lower` | Sin minúsculas en contraseña | incluidas |
| `--no-numbers` | Sin números en contraseña | incluidos |

---

## 💡 Ejemplos Avanzados

### Contraseñas solo con números (tipo PIN)
```bash
python3 modem_sticker_cli.py -n 10 --no-upper --no-lower
```

### Contraseñas sin mayúsculas (más fáciles de escribir)
```bash
python3 modem_sticker_cli.py -n 10 --no-upper
```

### Números aleatorios en vez de secuenciales
```bash
python3 modem_sticker_cli.py -n 10 --no-sequential
```

### Lote grande con contraseñas muy seguras
```bash
python3 modem_sticker_cli.py -n 50 -l 16
```

---

## 📁 Archivos Generados

Cada ejecución genera 2 archivos:

1. **PDF** - stickers_modems_[fecha].pdf
   - Listo para imprimir
   - Una página por sticker
   - Tamaño: 16cm x 5cm

2. **TXT** - stickers_modems_[fecha]_credentials.txt
   - Lista de todas las credenciales
   - Para respaldo y registro

---

## 🖨️ Imprimir desde Linux

### Usando lpr (command line)
```bash
lpr -o media=Custom.16x5cm test_stickers.pdf
```

### Usando CUPS web interface
1. Abre: http://localhost:631
2. Imprime el PDF desde ahí

### Copiar a Windows para imprimir
```bash
scp test_stickers.pdf usuario@windows-pc:/Users/usuario/Desktop/
```

---

## 🔄 Integración con Scripts

### Script bash para generar automáticamente
```bash
#!/bin/bash
# generate_batch.sh

DATE=$(date +%Y%m%d)
OUTPUT_DIR="/home/stickers/$DATE"

mkdir -p "$OUTPUT_DIR"

python3 modem_sticker_cli.py \
    -n 20 \
    -s 1000 \
    -o "$OUTPUT_DIR/batch_$DATE.pdf"

echo "Stickers generados en: $OUTPUT_DIR"
```

### Cronjob para generación programada
```bash
# Generar 10 stickers cada lunes a las 9am
0 9 * * 1 /usr/local/bin/python3 /opt/stickers/modem_sticker_cli.py -n 10
```

---

## 🐛 Solución de Problemas

### Error: "No module named 'qrcode'"
```bash
pip3 install qrcode[pil] reportlab Pillow --user
```

### Error: "Permission denied"
```bash
chmod +x modem_sticker_cli.py
```

### PDFs muy grandes
```bash
# Comprimir el PDF después de generarlo
gs -sDEVICE=pdfwrite -dCompatibilityLevel=1.4 -dPDFSETTINGS=/ebook \
   -dNOPAUSE -dQUIET -dBATCH \
   -sOutputFile=output_compressed.pdf input.pdf
```

---

## 📊 Ejemplos de Salida

### Terminal Output
```
============================================================
Generando 3 stickers...
============================================================

[1/3] Generando sticker...
  SSID: Wi-Fi_Rio&Sa1000
  Contraseña: seax9pvK
[2/3] Generando sticker...
  SSID: Wi-Fi_Rio&Sa1001
  Contraseña: SndhM7SF
[3/3] Generando sticker...
  SSID: Wi-Fi_Rio&Sa1002
  Contraseña: pcTFzb2p

============================================================
✓ ¡Completado exitosamente!
============================================================

Archivos generados:
  📄 PDF: test_stickers.pdf
  📝 Credenciales: test_stickers_credentials.txt

Total de stickers: 3
Tamaño de cada sticker: 16cm x 5cm
```

### Archivo de Credenciales (TXT)
```
============================================================
CREDENCIALES DE MÓDEMS - Rio&Sa Telecomunicaciones
Generado: 2025-01-31 14:30:22
============================================================

Número: 1000
SSID: Wi-Fi_Rio&Sa1000
Contraseña: seax9pvK
------------------------------------------------------------
Número: 1001
SSID: Wi-Fi_Rio&Sa1001
Contraseña: SndhM7SF
------------------------------------------------------------
```

---

## 🎯 Casos de Uso

### 1. Instalación Masiva
```bash
# Generar 100 stickers para una instalación grande
python3 modem_sticker_cli.py -n 100 -s 1000 -o instalacion_edificio_A.pdf
```

### 2. Contraseñas Temporales
```bash
# Contraseñas cortas para invitados
python3 modem_sticker_cli.py -n 10 -l 6 -o invitados.pdf
```

### 3. Alta Seguridad
```bash
# Contraseñas de 16 caracteres para oficinas
python3 modem_sticker_cli.py -n 20 -l 16 -o corporativo.pdf
```

---

## 🔐 Seguridad

- Las contraseñas se generan usando el módulo `random` de Python
- Para producción crítica, considera usar `secrets` module
- Guarda los archivos de credenciales en ubicaciones seguras
- No compartas PDFs por email sin cifrar

---

## 📞 Soporte

Para la versión GUI en Windows, usa: `modem_sticker_generator.py`
Para esta versión CLI, ideal para: servidores, automatización, Linux

---

**Versión**: 1.0.0  
**Fecha**: Enero 2025  
**Autor**: Rio&Sa Telecomunicaciones

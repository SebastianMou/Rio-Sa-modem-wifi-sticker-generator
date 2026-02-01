# Guía de Configuración para Doble Clic en Linux
## Generador de Stickers para Módems

Esta guía te muestra cómo configurar la aplicación para que funcione con **doble clic** en Linux.

---

## 🚀 Método 1: Usar run.sh (MÁS FÁCIL)

### Paso 1: Hacer el script ejecutable
Ya está listo, pero si necesitas hacerlo manualmente:

```bash
chmod +x run.sh
```

### Paso 2: Configurar tu administrador de archivos

#### En Ubuntu/GNOME (Nautilus):
1. Abre **Archivos** (Files)
2. Ve a **Preferencias** (Preferences) → pestaña **Comportamiento** (Behavior)
3. En "Archivos de texto ejecutables" selecciona:
   - **"Preguntar qué hacer"** o
   - **"Ejecutar archivos de texto ejecutables al abrirlos"**

#### En KDE (Dolphin):
1. Abre **Dolphin**
2. Ve a **Configuración** → **Configurar Dolphin**
3. En **General** → **Confirmaciones**
4. Marca **"Preguntar confirmación para ejecutar scripts"**

#### En XFCE (Thunar):
1. Abre **Thunar**
2. Ve a **Editar** → **Preferencias**
3. Pestaña **Avanzado**
4. En "Archivos ejecutables de texto" selecciona **"Preguntar siempre"**

### Paso 3: Doble clic
1. **Doble clic** en `run.sh`
2. Si te pregunta, selecciona **"Ejecutar"** o **"Run"**
3. ¡La aplicación se abrirá!

---

## 🖥️ Método 2: Crear acceso directo en el escritorio

### Opción A: Usando el archivo .desktop

1. **Copia el archivo al escritorio:**
   ```bash
   cp Generador_Stickers.desktop ~/Desktop/
   ```

2. **Dale permisos de ejecución:**
   ```bash
   chmod +x ~/Desktop/Generador_Stickers.desktop
   ```

3. **Confía en el lanzador** (Ubuntu 22.04+):
   - Clic derecho en el icono del escritorio
   - Selecciona "Allow Launching" o "Permitir lanzar"

4. **Doble clic** en el icono y listo!

### Opción B: Crear tu propio .desktop personalizado

1. **Crea el archivo:**
   ```bash
   nano ~/Desktop/GeneradorModems.desktop
   ```

2. **Pega este contenido** (ajusta la ruta):
   ```ini
   [Desktop Entry]
   Version=1.0
   Type=Application
   Name=Generador de Stickers
   Comment=Genera stickers para módems
   Exec=/ruta/completa/a/run.sh
   Icon=network-wireless
   Terminal=true
   Categories=Utility;
   ```

3. **Reemplaza** `/ruta/completa/a/run.sh` con la ruta real:
   ```bash
   # Para obtener la ruta completa:
   cd /carpeta/donde/estan/los/archivos
   pwd
   # Copia esa ruta y úsala arriba
   ```

4. **Guarda** (Ctrl+O, Enter, Ctrl+X)

5. **Haz ejecutable:**
   ```bash
   chmod +x ~/Desktop/GeneradorModems.desktop
   ```

---

## 🎯 Método 3: Ejecutar directamente el archivo Python

Si prefieres ejecutar el archivo Python directamente:

### Para la versión GUI:
```bash
chmod +x modem_sticker_generator.py
./modem_sticker_generator.py
```

O doble clic en `modem_sticker_generator.py` (si tu sistema lo permite)

### Para la versión CLI:
```bash
chmod +x modem_sticker_cli.py
./modem_sticker_cli.py -n 5
```

---

## 📋 Requisitos Previos

### Instalar Python3 (si no lo tienes)
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip

# Fedora
sudo dnf install python3 python3-pip

# Arch Linux
sudo pacman -S python python-pip
```

### Instalar dependencias de Python
```bash
pip3 install qrcode[pil] reportlab Pillow --user
```

### Instalar tkinter (solo para versión GUI)
```bash
# Ubuntu/Debian
sudo apt install python3-tk

# Fedora
sudo dnf install python3-tkinter

# Arch Linux
sudo pacman -S tk
```

---

## ✅ Verificar la Instalación

### Test 1: Verificar Python
```bash
python3 --version
# Debería mostrar: Python 3.8+ o superior
```

### Test 2: Verificar dependencias
```bash
python3 -c "import qrcode, reportlab; print('✓ Dependencias OK')"
```

### Test 3: Verificar tkinter (GUI)
```bash
python3 -c "import tkinter; print('✓ GUI disponible')"
```

### Test 4: Probar la aplicación
```bash
# Versión CLI
./modem_sticker_cli.py -n 1

# Versión GUI (si tkinter está instalado)
./modem_sticker_generator.py
```

---

## 🎨 Personalizar el Icono del Escritorio

Si quieres un icono personalizado:

1. **Descarga o crea un icono** (formato .png o .svg)
   - Ejemplo: guarda como `modem_icon.png`

2. **Edita el archivo .desktop:**
   ```bash
   nano ~/Desktop/Generador_Stickers.desktop
   ```

3. **Cambia la línea Icon:**
   ```ini
   Icon=/ruta/completa/a/modem_icon.png
   ```

4. **Guarda y cierra**

---

## 🔧 Solución de Problemas

### Problema: "Permission denied" al hacer doble clic

**Solución:**
```bash
chmod +x run.sh
chmod +x modem_sticker_generator.py
chmod +x modem_sticker_cli.py
```

### Problema: Se abre en editor de texto en vez de ejecutarse

**Solución:**
Cambia la configuración de tu administrador de archivos (ver Método 1, Paso 2)

### Problema: "No such file or directory"

**Solución:**
Asegúrate de estar en la carpeta correcta:
```bash
cd /carpeta/donde/estan/los/archivos
./run.sh
```

### Problema: "No module named 'tkinter'"

**Solución 1:** Instalar tkinter:
```bash
sudo apt install python3-tk
```

**Solución 2:** Usar la versión CLI en vez de GUI:
```bash
./modem_sticker_cli.py -n 5
```

### Problema: El script se cierra inmediatamente

**Solución:**
Ejecuta desde terminal para ver el error:
```bash
bash run.sh
```

---

## 🚀 Inicio Rápido (Resumen)

**Para Ubuntu/Debian:**
```bash
# 1. Instalar todo lo necesario
sudo apt update
sudo apt install python3 python3-pip python3-tk
pip3 install qrcode[pil] reportlab Pillow --user

# 2. Hacer ejecutable
chmod +x run.sh

# 3. Configurar doble clic en Nautilus
# Archivos → Preferencias → Comportamiento → Ejecutar archivos ejecutables

# 4. ¡Doble clic en run.sh!
```

**Para otras distribuciones:**
Adapta los comandos de instalación según tu gestor de paquetes (dnf, pacman, etc.)

---

## 📱 ¿Qué hace el run.sh?

El script `run.sh` es inteligente y hace lo siguiente:

1. ✅ **Detecta si Python3 está instalado**
   - Si no está, te dice cómo instalarlo

2. ✅ **Verifica las dependencias**
   - Si faltan, las instala automáticamente

3. ✅ **Detecta si tienes tkinter (GUI)**
   - Si tienes: abre la interfaz gráfica
   - Si no tienes: usa la versión CLI interactiva

4. ✅ **Modo interactivo en CLI**
   - Te pregunta cuántos stickers quieres
   - Te pregunta la longitud de contraseña
   - Te pregunta el número inicial
   - Genera los stickers

5. ✅ **Muestra mensajes de error útiles**
   - Te dice exactamente qué falta
   - Te da los comandos para arreglarlo

---

## 💡 Recomendaciones

### Para uso diario:
- Usa el **Método 1** (run.sh) → Más simple y funciona siempre

### Para tener acceso rápido:
- Usa el **Método 2** (icono en escritorio) → Un clic desde el escritorio

### Para automatización:
- Usa directamente el **CLI** con scripts bash

---

## 📞 Ayuda Adicional

Si tienes problemas:

1. **Lee los mensajes de error** que muestra el script
2. **Ejecuta desde terminal** para ver detalles: `bash run.sh`
3. **Verifica permisos:** `ls -l run.sh` (debe mostrar `-rwxr-xr-x`)
4. **Verifica dependencias:** `python3 -c "import qrcode, reportlab"`

---

**¡Listo! Ahora puedes usar el generador de stickers con doble clic en Linux!** 🎉

---

© 2025 Rio&Sa Telecomunicaciones

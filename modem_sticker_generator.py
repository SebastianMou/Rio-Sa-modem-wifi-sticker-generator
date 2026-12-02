#!/usr/bin/env python3
"""
Modem Sticker Generator - Modern GUI Version with Rio&Sa Logo Colors
Generates modem stickers with SSID, password, QR code, and company information
Author: Rio&Sa Telecomunicaciones
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import qrcode
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import random
import string
import os
from datetime import datetime
from io import BytesIO
from PIL import Image
try:
    from PIL import ImageTk
except ImportError:
    ImageTk = None
import threading
from PIL import ImageDraw


# Logo is looked up next to this script, so it works from any folder
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(SCRIPT_DIR, "RIOlogo(png).png")

# Colors (RGB 0-1)
DARK = (0.10, 0.11, 0.24)          # #1a1c3d  main text
BLUE = (0.29, 0.60, 0.85)          # #4a9ad8  info box border
BLUE_FILL = (0.93, 0.96, 0.99)     # #eef5fd  info box fill
PILL_FILL = (0.86, 0.91, 0.97)     # #dbe9f7  SSID/password background
RING = (0.60, 0.79, 0.93)          # #99caee  ring around logo
RED_BORDER = (0.88, 0.45, 0.45)    # #e07373  warning border
RED_FILL = (0.99, 0.93, 0.93)      # #fdeded  warning fill
RED_TEXT = (0.60, 0.11, 0.11)      # #991c1c  warning text

NOTICE_BOLD = "IMPORTANTE:"
NOTICE_TEXT = ("Equipo propiedad de Rio&Sa Telecomunicaciones. En caso de cancelación "
               "del servicio, el equipo deberá ser entregado al encargado para su debida "
               "recepción. Queda estrictamente prohibida la venta, préstamo o uso del "
               "equipo fuera de la empresa.")


def load_round_logo():
    """Load the logo cut into a circle. Returns an ImageReader or None."""
    if not os.path.exists(LOGO_PATH):
        return None
    try:
        img = Image.open(LOGO_PATH).convert("RGB")
        side = min(img.size)
        left = (img.width - side) // 2
        top = (img.height - side) // 2
        img = img.crop((left, top, left + side, top + side)).resize((800, 800), Image.LANCZOS)
        mask = Image.new("L", img.size, 0)
        ImageDraw.Draw(mask).ellipse((4, 4, img.width - 4, img.height - 4), fill=255)
        img.putalpha(mask)
        buf = BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        return ImageReader(buf)
    except Exception as e:
        print(f"Could not load logo: {e}")
        return None


def fit_font(c, text, font, size, max_width, min_size=5):
    """Shrink font size until text fits in max_width."""
    while size > min_size and c.stringWidth(text, font, size) > max_width:
        size -= 0.25
    return size


def wrap_notice(c, max_width, size):
    """Wrap the notice; first word is bold. Returns list of lines of (text, font) parts."""
    words = [(NOTICE_BOLD, "Helvetica-Bold")] + [(w, "Helvetica") for w in NOTICE_TEXT.split()]
    lines, line, width = [], [], 0
    space = c.stringWidth(" ", "Helvetica", size)
    for word, font in words:
        w = c.stringWidth(word, font, size)
        if line and width + space + w > max_width:
            lines.append(line)
            line, width = [], 0
        if line:
            width += space
        line.append((word, font))
        width += w
    if line:
        lines.append(line)
    return lines


def draw_sticker(c, W, H, ssid, password, qr_image, logo_reader):
    """Draw one sticker with its bottom-left corner at (0, 0)."""
    # --- Outer card ---
    c.setFillColorRGB(0.92, 0.92, 0.93)
    c.roundRect(0, 0, W, H, 0.3 * cm, fill=1, stroke=0)
    m = 0.1 * cm
    c.setFillColorRGB(1, 1, 1)
    c.roundRect(m, m, W - 2 * m, H - 2 * m, 0.25 * cm, fill=1, stroke=0)

    # --- Left: round logo with light-blue ring ---
    logo_d = 3.2 * cm
    logo_cx = 2.35 * cm
    logo_cy = H / 2
    c.setFillColorRGB(*RING)
    c.circle(logo_cx, logo_cy, logo_d / 2 + 0.1 * cm, fill=1, stroke=0)
    if logo_reader is not None:
        c.drawImage(logo_reader, logo_cx - logo_d / 2, logo_cy - logo_d / 2,
                    width=logo_d, height=logo_d, mask='auto')
    else:
        c.setFillColorRGB(*DARK)
        c.circle(logo_cx, logo_cy, logo_d / 2, fill=1, stroke=0)

    # --- Middle: blue info box ---
    box_x = 4.5 * cm
    box_w = 7.0 * cm
    pad = 0.35 * cm
    info_top = H - 0.45 * cm
    info_bottom = 1.95 * cm
    c.setFillColorRGB(*BLUE_FILL)
    c.setStrokeColorRGB(*BLUE)
    c.setLineWidth(1.6)
    c.roundRect(box_x, info_bottom, box_w, info_top - info_bottom, 0.2 * cm, fill=1, stroke=1)

    tx = box_x + pad
    inner_w = box_w - 2 * pad
    title_size = fit_font(c, "TELECOMUNICACIONES", "Helvetica-Bold", 13, inner_w)
    c.setFillColorRGB(*DARK)
    c.setFont("Helvetica-Bold", title_size)
    y = info_top - 0.55 * cm
    c.drawString(tx, y, "RIO&SA")
    y -= title_size * 1.1
    c.drawString(tx, y, "TELECOMUNICACIONES")

    # SSID / Contraseña rows with bullet and pill
    label_size = 9.5
    value_size = 10
    value_x = tx + 2.85 * cm
    rows = [("SSID:", ssid), ("Contraseña:", password)]
    row_y = y - 0.6 * cm
    for label, value in rows:
        c.setFillColorRGB(*DARK)
        c.rect(tx, row_y + 0.04 * cm, 0.17 * cm, 0.17 * cm, fill=1, stroke=0)   # square bullet
        c.setFont("Helvetica-Bold", label_size)
        c.drawString(tx + 0.3 * cm, row_y, label)
        vs = fit_font(c, value, "Courier", value_size, box_x + box_w - pad - value_x - 0.4 * cm)
        pill_w = c.stringWidth(value, "Courier", vs) + 0.4 * cm
        c.setFillColorRGB(*PILL_FILL)
        c.roundRect(value_x, row_y - 0.13 * cm, pill_w, 0.5 * cm, 0.08 * cm, fill=1, stroke=0)
        c.setFillColorRGB(*DARK)
        c.setFont("Courier", vs)
        c.drawString(value_x + 0.2 * cm, row_y, value)
        row_y -= 0.6 * cm

    # --- Middle bottom: red warning box ---
    warn_top = info_bottom - 0.12 * cm
    warn_bottom = 0.5 * cm
    c.setFillColorRGB(*RED_FILL)
    c.setStrokeColorRGB(*RED_BORDER)
    c.setLineWidth(1.2)
    c.roundRect(box_x, warn_bottom, box_w, warn_top - warn_bottom, 0.15 * cm, fill=1, stroke=1)

    # Pick the biggest font size (max 6pt) where the notice fits in the box
    wpad = 0.25 * cm
    avail_h = warn_top - warn_bottom - 2 * wpad + 0.1 * cm
    size = 6
    while size > 3:
        lines = wrap_notice(c, box_w - 2 * wpad, size)
        if len(lines) * size * 1.25 <= avail_h:
            break
        size -= 0.25
    y = warn_top - wpad - size * 0.8
    c.setFillColorRGB(*RED_TEXT)
    space = c.stringWidth(" ", "Helvetica", size)
    for line in lines:
        x = box_x + wpad
        for word, font in line:
            c.setFont(font, size)
            c.drawString(x, y, word)
            x += c.stringWidth(word, font, size) + space
        y -= size * 1.25

    # --- Right: QR in a white card with soft shadow ---
    card = 3.0 * cm
    card_x = W - 0.85 * cm - card
    card_y = 1.25 * cm
    for i, g in enumerate((0.95, 0.92, 0.89)):
        o = (3 - i) * 0.03 * cm
        c.setFillColorRGB(g, g, g)
        c.roundRect(card_x - o + 0.02 * cm, card_y - o - 0.03 * cm, card + 2 * o, card + 2 * o,
                    0.2 * cm + o, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1)
    c.roundRect(card_x, card_y, card, card, 0.2 * cm, fill=1, stroke=0)
    qpad = 0.12 * cm
    c.drawImage(qr_image, card_x + qpad, card_y + qpad, width=card - 2 * qpad, height=card - 2 * qpad)

    c.setFillColorRGB(*DARK)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawCentredString(card_x + card / 2, 0.62 * cm, "Escanear para conectar")


class ModemStickerGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Generador de Stickers para Módems - Rio&Sa Telecomunicaciones")
        self.root.geometry("900x800")
        self.root.resizable(True, True)
        
        # Configure colors - Modern theme
        self.bg_color = "#f5f5f5"
        self.primary_color = "#2563eb"
        self.secondary_color = "#1e40af"
        self.success_color = "#10b981"
        self.text_color = "#1f2937"
        
        self.root.configure(bg=self.bg_color)
        
        # Configure modern style
        style = ttk.Style()
        style.theme_use('clam')
        
        # Custom styles
        style.configure("Title.TLabel", 
                       font=("Segoe UI", 18, "bold"), 
                       foreground=self.primary_color,
                       background=self.bg_color)
        
        style.configure("Subtitle.TLabel", 
                       font=("Segoe UI", 11), 
                       foreground="#6b7280",
                       background=self.bg_color)
        
        style.configure("Modern.TLabel",
                       font=("Segoe UI", 10),
                       background=self.bg_color,
                       foreground=self.text_color)
        
        style.configure("Modern.TFrame",
                       background=self.bg_color)
        
        style.configure("Card.TFrame",
                       background="white",
                       relief="flat")
        
        # Main container
        main_container = tk.Frame(root, bg=self.bg_color)
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # ========== HEADER SECTION ==========
        header_frame = ttk.Frame(main_container, style="Modern.TFrame")
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Logo section
        logo_frame = ttk.Frame(header_frame, style="Modern.TFrame")
        logo_frame.pack(side=tk.LEFT)
        
        # Try to load logo
        try:
            logo_path = LOGO_PATH
            if os.path.exists(logo_path):
                logo_image = Image.open(logo_path)
                # Resize logo to fit nicely
                logo_image = logo_image.resize((80, 80), Image.Resampling.LANCZOS)
                self.logo_photo = ImageTk.PhotoImage(logo_image)
                logo_label = tk.Label(logo_frame, image=self.logo_photo, bg=self.bg_color)
                logo_label.pack(side=tk.LEFT, padx=(0, 15))
        except Exception as e:
            print(f"Could not load logo: {e}")
        
        # Title section
        title_frame = ttk.Frame(header_frame, style="Modern.TFrame")
        title_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        title_label = ttk.Label(
            title_frame, 
            text="Generador de Stickers para Módems",
            style="Title.TLabel"
        )
        title_label.pack(anchor=tk.W)
        
        subtitle_label = ttk.Label(
            title_frame,
            text="Rio&Sa Telecomunicaciones",
            style="Subtitle.TLabel"
        )
        subtitle_label.pack(anchor=tk.W)
        
        # ========== CONFIGURATION CARD ==========
        config_card = tk.Frame(main_container, bg="white", relief="flat", bd=0)
        config_card.pack(fill=tk.X, pady=(0, 15))
        
        # Add subtle shadow effect with border
        config_card.configure(highlightbackground="#e5e7eb", highlightthickness=1)
        
        config_inner = tk.Frame(config_card, bg="white")
        config_inner.pack(fill=tk.BOTH, padx=20, pady=20)
        
        # Card title
        card_title = tk.Label(
            config_inner,
            text="⚙️ Configuración",
            font=("Segoe UI", 12, "bold"),
            bg="white",
            fg=self.text_color
        )
        card_title.grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 15))
        
        # Configuration options in a grid
        row = 1
        
        # Number of stickers
        tk.Label(config_inner, text="Cantidad de stickers:", 
                font=("Segoe UI", 10), bg="white", fg=self.text_color).grid(
            row=row, column=0, sticky=tk.W, pady=8, padx=(0, 10)
        )
        self.num_stickers_var = tk.IntVar(value=1)
        num_stickers_spinbox = ttk.Spinbox(
            config_inner,
            from_=1,
            to=100,
            textvariable=self.num_stickers_var,
            width=35,
            font=("Segoe UI", 10)
        )
        num_stickers_spinbox.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=8)
        row += 1
        
        # Password length
        tk.Label(config_inner, text="Longitud de contraseña:", 
                font=("Segoe UI", 10), bg="white", fg=self.text_color).grid(
            row=row, column=0, sticky=tk.W, pady=8, padx=(0, 10)
        )
        self.password_length_var = tk.IntVar(value=8)
        password_length_spinbox = ttk.Spinbox(
            config_inner,
            from_=4,
            to=16,
            textvariable=self.password_length_var,
            width=35,
            font=("Segoe UI", 10)
        )
        password_length_spinbox.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=8)
        row += 1
        
        # SSID number range (always random, no repeats within a batch)
        tk.Label(config_inner, text="Número mínimo para SSID:", 
                font=("Segoe UI", 10), bg="white", fg=self.text_color).grid(
            row=row, column=0, sticky=tk.W, pady=8, padx=(0, 10)
        )
        self.ssid_min_var = tk.IntVar(value=1000)
        ssid_min_spinbox = ttk.Spinbox(
            config_inner,
            from_=1,
            to=99998,
            textvariable=self.ssid_min_var,
            width=35,
            font=("Segoe UI", 10)
        )
        ssid_min_spinbox.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=8)
        row += 1
        
        tk.Label(config_inner, text="Número máximo para SSID:", 
                font=("Segoe UI", 10), bg="white", fg=self.text_color).grid(
            row=row, column=0, sticky=tk.W, pady=8, padx=(0, 10)
        )
        self.ssid_max_var = tk.IntVar(value=9999)
        ssid_max_spinbox = ttk.Spinbox(
            config_inner,
            from_=2,
            to=99999,
            textvariable=self.ssid_max_var,
            width=35,
            font=("Segoe UI", 10)
        )
        ssid_max_spinbox.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=8)
        row += 1
        
        config_inner.columnconfigure(1, weight=1)
        
        # ========== ACTION BUTTONS ==========
        button_card = tk.Frame(main_container, bg="white", relief="flat", bd=0)
        button_card.pack(fill=tk.X, pady=(0, 15))
        button_card.configure(highlightbackground="#e5e7eb", highlightthickness=1)
        
        button_inner = tk.Frame(button_card, bg="white")
        button_inner.pack(fill=tk.X, padx=20, pady=15)
        
        # Generate button with modern styling
        self.generate_button = tk.Button(
            button_inner,
            text="🚀 Generar Stickers",
            command=self.generate_stickers_thread,
            font=("Segoe UI", 11, "bold"),
            bg=self.primary_color,
            fg="white",
            activebackground=self.secondary_color,
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            padx=30,
            pady=12
        )
        self.generate_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # Clear button
        clear_button = tk.Button(
            button_inner,
            text="🗑️ Limpiar Terminal",
            command=self.clear_terminal,
            font=("Segoe UI", 10),
            bg="#6b7280",
            fg="white",
            activebackground="#4b5563",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            padx=20,
            pady=12
        )
        clear_button.pack(side=tk.LEFT)
        
        # ========== PROGRESS BAR ==========
        progress_card = tk.Frame(main_container, bg="white", relief="flat", bd=0)
        progress_card.pack(fill=tk.X, pady=(0, 15))
        progress_card.configure(highlightbackground="#e5e7eb", highlightthickness=1)
        
        progress_inner = tk.Frame(progress_card, bg="white")
        progress_inner.pack(fill=tk.X, padx=20, pady=15)
        
        progress_label = tk.Label(
            progress_inner,
            text="Progreso:",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg=self.text_color
        )
        progress_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.progress = ttk.Progressbar(
            progress_inner,
            mode='determinate',
            length=400
        )
        self.progress.pack(fill=tk.X)
        
        # ========== TERMINAL OUTPUT ==========
        terminal_card = tk.Frame(main_container, bg="white", relief="flat", bd=0)
        terminal_card.pack(fill=tk.BOTH, expand=True)
        terminal_card.configure(highlightbackground="#e5e7eb", highlightthickness=1)
        
        terminal_inner = tk.Frame(terminal_card, bg="white")
        terminal_inner.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        terminal_label = tk.Label(
            terminal_inner,
            text="📟 Terminal de Salida",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg=self.text_color
        )
        terminal_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.terminal = scrolledtext.ScrolledText(
            terminal_inner,
            height=12,
            font=("Consolas", 9),
            bg="#1e293b",
            fg="#e2e8f0",
            insertbackground="white",
            relief="flat"
        )
        self.terminal.pack(fill=tk.BOTH, expand=True)
        
        # Configure text tags for colored output
        self.terminal.tag_config("success", foreground="#10b981")
        self.terminal.tag_config("error", foreground="#ef4444")
        self.terminal.tag_config("info", foreground="#3b82f6")
        self.terminal.tag_config("warning", foreground="#f59e0b")
        
        # Initial message
        self.log_terminal("✨ Sistema listo. Configure los parámetros y presione 'Generar Stickers'", "info")
        
    def log_terminal(self, message, tag="info"):
        """Add a message to the terminal with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.terminal.insert(tk.END, f"[{timestamp}] {message}\n", tag)
        self.terminal.see(tk.END)
        self.root.update()
        
    def clear_terminal(self):
        """Clear the terminal output"""
        self.terminal.delete(1.0, tk.END)
        self.log_terminal("🧹 Terminal limpiado", "info")
        
    def generate_password(self, length=8):
        """Generate a random password"""
        characters = string.ascii_letters + string.digits
        return ''.join(random.choice(characters) for _ in range(length))
        
    def generate_qr_code(self, ssid, password):
        """Generate QR code for WiFi credentials"""
        wifi_string = f"WIFI:T:WPA;S:{ssid};P:{password};;"
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=10,
            border=1,
        )
        qr.add_data(wifi_string)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to bytes for PDF
        img_buffer = BytesIO()
        img.save(img_buffer, format='PNG')
        img_buffer.seek(0)
        
        return ImageReader(img_buffer)
        
    def generate_stickers_thread(self):
        """Run sticker generation in a separate thread"""
        thread = threading.Thread(target=self.generate_stickers)
        thread.daemon = True
        thread.start()
        
    def generate_stickers(self):
        """Generate PDF with modem stickers"""
        try:
            self.generate_button.configure(state=tk.DISABLED)
            self.log_terminal("🔧 Iniciando generación de stickers...", "info")
            
            # Get parameters
            num_stickers = self.num_stickers_var.get()
            password_length = self.password_length_var.get()
            ssid_min = self.ssid_min_var.get()
            ssid_max = self.ssid_max_var.get()
            
            if ssid_min >= ssid_max:
                raise ValueError("El número mínimo para SSID debe ser menor que el máximo")
            if (ssid_max - ssid_min + 1) < num_stickers:
                raise ValueError("El rango de números SSID no es suficiente para generar todos los stickers sin repetir")
            
            self.log_terminal(f"📊 Parámetros: {num_stickers} stickers, contraseñas de {password_length} caracteres", "info")
            
            # Configure progress bar
            self.progress['maximum'] = num_stickers
            self.progress['value'] = 0
            
            # Setup output file
            desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
            if not os.path.exists(desktop_path):
                desktop_path = os.path.expanduser("~")
                
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = os.path.join(desktop_path, f"stickers_modems_{timestamp}.pdf")
            
            self.log_terminal(f"📁 Archivo de salida: {os.path.basename(output_file)}", "info")
            
            
            # Create PDF with letter size (carta)
            from reportlab.lib.pagesizes import letter
            page_width, page_height = letter  # 8.5" x 11" = 21.59cm x 27.94cm
            
            # Sticker dimensions (compact size so it fits on the modem/router itself)
            sticker_width = 16 * cm
            sticker_height = 5 * cm
            
            # Margins and layout
            margin_x = (page_width - sticker_width) / 2  # Center horizontally
            margin_top = 1 * cm
            margin_bottom = 1 * cm
            sticker_spacing = 0.2 * cm  # Space between stickers
            
            # Calculate stickers per page dynamically based on sticker height
            available_height = page_height - margin_top - margin_bottom
            stickers_per_page = max(1, int((available_height + sticker_spacing) // (sticker_height + sticker_spacing)))
            
            c = canvas.Canvas(output_file, pagesize=letter)
            
            # Prepare the round logo once (reused on every sticker)
            logo_reader = load_round_logo()
            
            # Store credentials
            credentials_list = []
            used_numbers = set()
            
            for i in range(num_stickers):
                # Calculate position on page
                sticker_index_on_page = i % stickers_per_page
                
                # Start new page if needed (except for first sticker)
                if i > 0 and sticker_index_on_page == 0:
                    c.showPage()
                
                # Calculate Y position (top to bottom)
                y_position = page_height - margin_top - (sticker_index_on_page + 1) * sticker_height - (sticker_index_on_page * sticker_spacing)
                
                # Save graphics state
                c.saveState()
                
                # Translate to sticker position
                c.translate(margin_x, y_position)
                self.log_terminal(f"🔨 Generando sticker {i + 1}/{num_stickers}...", "info")
                
                # Generate credentials (always random and unique within this batch)
                while True:
                    number = random.randint(ssid_min, ssid_max)
                    if number not in used_numbers:
                        used_numbers.add(number)
                        break
                    
                ssid = f"Wi-Fi_Rio&Sa{number}"
                password = self.generate_password(password_length)
                
                credentials_list.append({
                    'number': number,
                    'ssid': ssid,
                    'password': password
                })
                
                # Generate QR code
                qr_image = self.generate_qr_code(ssid, password)
                
                # ====== RIO&SA STICKER DESIGN (16cm x 5cm) ======
                draw_sticker(c, sticker_width, sticker_height, ssid, password, qr_image, logo_reader)
                
                c.restoreState()
                
                # Update progress
                self.progress['value'] = i + 1
                self.root.update()
            
            # Save PDF
            c.save()
            self.log_terminal("✅ PDF generado exitosamente", "success")
            
            # Save credentials
            txt_filename = output_file.replace('.pdf', '_credentials.txt')
            with open(txt_filename, 'w', encoding='utf-8') as f:
                f.write("=" * 60 + "\n")
                f.write("CREDENCIALES DE MÓDEMS - Rio&Sa Telecomunicaciones\n")
                f.write(f"Generado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 60 + "\n\n")
                
                for cred in credentials_list:
                    f.write(f"Número: {cred['number']}\n")
                    f.write(f"SSID: {cred['ssid']}\n")
                    f.write(f"Contraseña: {cred['password']}\n")
                    f.write("-" * 60 + "\n")
            
            self.log_terminal("✅ Archivo de credenciales generado", "success")
            self.log_terminal(f"📄 PDF: {os.path.basename(output_file)}", "success")
            self.log_terminal(f"📝 Credenciales: {os.path.basename(txt_filename)}", "success")
            self.log_terminal(f"🎉 ¡Proceso completado! Total: {num_stickers} stickers", "success")
            
            # Success message
            messagebox.showinfo(
                "Éxito",
                f"✅ Se generaron {num_stickers} stickers exitosamente.\n\n"
                f"📁 Ubicación: {desktop_path}\n\n"
                f"📄 {os.path.basename(output_file)}\n"
                f"📝 {os.path.basename(txt_filename)}"
            )
            
        except Exception as e:
            self.log_terminal(f"❌ ERROR: {str(e)}", "error")
            messagebox.showerror("Error", f"Ocurrió un error:\n{str(e)}")
            
        finally:
            self.progress['value'] = 0
            self.generate_button.configure(state=tk.NORMAL)


def main():
    root = tk.Tk()
    app = ModemStickerGenerator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
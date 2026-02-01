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
            logo_path = "RIOlogo(png).png"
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
        
        # SSID number start
        tk.Label(config_inner, text="Número inicial para SSID:", 
                font=("Segoe UI", 10), bg="white", fg=self.text_color).grid(
            row=row, column=0, sticky=tk.W, pady=8, padx=(0, 10)
        )
        self.ssid_start_var = tk.IntVar(value=1000)
        ssid_start_spinbox = ttk.Spinbox(
            config_inner,
            from_=1,
            to=99999,
            textvariable=self.ssid_start_var,
            width=35,
            font=("Segoe UI", 10)
        )
        ssid_start_spinbox.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=8)
        row += 1
        
        # Checkboxes section
        checkbox_frame = tk.Frame(config_inner, bg="white")
        checkbox_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.sequential_var = tk.BooleanVar(value=True)
        sequential_check = tk.Checkbutton(
            checkbox_frame,
            text="Usar números secuenciales",
            variable=self.sequential_var,
            font=("Segoe UI", 9),
            bg="white",
            fg=self.text_color,
            activebackground="white"
        )
        sequential_check.pack(side=tk.LEFT, padx=(0, 15))
        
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
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=2,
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
            ssid_start = self.ssid_start_var.get()
            sequential = self.sequential_var.get()
            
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
            
            # Company text
            company_text = ("IMPORTANTE: Equipo propiedad de Rio&Sa Telecomunicaciones. "
                          "En caso de cancelación del servicio, el equipo deberá ser entregado "
                          "al encargado para su debida recepción. Queda estrictamente prohibida "
                          "la venta, préstamo o uso del equipo fuera de la empresa.")
            
            # Create PDF with letter size (carta)
            from reportlab.lib.pagesizes import letter
            page_width, page_height = letter  # 8.5" x 11" = 21.59cm x 27.94cm
            
            # Sticker dimensions
            sticker_width = 19 * cm  # Slightly narrower to fit with margins
            sticker_height = 5 * cm
            
            # Margins and layout
            margin_x = (page_width - sticker_width) / 2  # Center horizontally
            margin_top = 1 * cm
            sticker_spacing = 0.3 * cm  # Space between stickers
            
            # Calculate stickers per page
            stickers_per_page = 5  # 5 stickers of 5cm + spacing fits nicely in letter
            
            c = canvas.Canvas(output_file, pagesize=letter)
            
            # Store credentials
            credentials_list = []
            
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
                
                # Generate credentials
                if sequential:
                    number = ssid_start + i
                else:
                    number = random.randint(1000, 99999)
                    
                ssid = f"Wi-Fi_Rio&Sa{number}"
                password = self.generate_password(password_length)
                
                credentials_list.append({
                    'number': number,
                    'ssid': ssid,
                    'password': password
                })
                
                # Generate QR code
                qr_image = self.generate_qr_code(ssid, password)
                
                # ====== RIO&SA LOGO-INSPIRED STICKER DESIGN ======
                # Colors from Rio&Sa logo
                bg_purple_dark = (0.10, 0.10, 0.24)  # Deep purple #1a1a3e
                bg_purple_light = (0.18, 0.11, 0.31)  # Lighter purple #2d1b4e
                accent_cyan = (0.26, 0.60, 0.88)  # Cyan #4299e1
                accent_magenta = (0.85, 0.27, 0.93)  # Magenta #d946ef
                accent_red = (1, 0.09, 0.26)  # Red #ff1744
                text_dark = (0.10, 0.10, 0.24)  # Dark text #1a1a3e
                
                # Light gray background (like in HTML version)
                c.setFillColorRGB(0.94, 0.94, 0.94)  # #f0f0f0
                c.rect(0, 0, sticker_width, sticker_height, fill=1, stroke=0)
                
                # White content card with shadow effect
                card_margin = 0.3 * cm
                card_width = sticker_width - (2 * card_margin)
                card_height = sticker_height - (2 * card_margin)
                
                # Shadow
                c.setFillColorRGB(0, 0, 0)
                c.setFillAlpha(0.1)
                c.roundRect(card_margin + 0.05 * cm, card_margin - 0.05 * cm, 
                           card_width, card_height, 0.3 * cm, fill=1, stroke=0)
                c.setFillAlpha(1)
                
                # White card
                c.setFillColorRGB(1, 1, 1)
                c.roundRect(card_margin, card_margin, card_width, card_height, 
                           0.3 * cm, fill=1, stroke=0)
                
                # Subtle network pattern overlay
                c.setStrokeColorRGB(*accent_cyan)
                c.setStrokeAlpha(0.05)
                c.setLineWidth(0.3)
                for x_pos in range(5):
                    for y_pos in range(3):
                        x1 = card_margin + x_pos * 1.2 * cm
                        y1 = card_margin + y_pos * 0.8 * cm
                        x2 = x1 + 1.2 * cm
                        y2 = y1 + 0.8 * cm
                        if x2 < card_margin + card_width and y2 < card_margin + card_height:
                            c.line(x1, y1, x2, y2)
                c.setStrokeAlpha(1)
                
                # === LEFT SECTION: LOGO (ROUND/CIRCULAR) ===
                logo_x = card_margin + 0.5 * cm
                logo_size = 3.5 * cm
                logo_y = card_margin + (card_height - logo_size) / 2
                
                try:
                    if os.path.exists("RIOlogo(png).png"):
                        logo_img = Image.open("RIOlogo(png).png")
                        if logo_img.mode != 'RGB':
                            logo_img = logo_img.convert('RGB')
                        
                        # Create circular mask
                        mask = Image.new('L', (logo_img.width, logo_img.height), 0)
                        from PIL import ImageDraw
                        draw = ImageDraw.Draw(mask)
                        draw.ellipse((0, 0, logo_img.width, logo_img.height), fill=255)
                        
                        # Apply circular mask
                        logo_img.putalpha(mask)
                        
                        logo_buffer = BytesIO()
                        logo_img.save(logo_buffer, format='PNG')
                        logo_buffer.seek(0)
                        logo_reader = ImageReader(logo_buffer)
                        
                        # Place circular logo
                        c.drawImage(logo_reader, logo_x, logo_y, 
                                   width=logo_size, height=logo_size, 
                                   mask='auto', preserveAspectRatio=True)
                except Exception as e:
                    pass
                
                # === MIDDLE SECTION: CREDENTIALS ===
                cred_x = logo_x + logo_size + 0.6 * cm
                cred_width = sticker_width - cred_x - 4.5 * cm
                cred_y = card_margin + card_height - 0.5 * cm  # Reduced from 0.8 to 0.5
                
                # Credentials box with cyan border
                box_padding = 0.4 * cm
                box_height = 2.2 * cm
                box_y = cred_y - box_height
                
                # Light blue background
                c.setFillColorRGB(0.96, 0.98, 1)  # Very light blue
                c.roundRect(cred_x, box_y, cred_width, box_height, 
                           0.2 * cm, fill=1, stroke=0)
                
                # Cyan border
                c.setStrokeColorRGB(*accent_cyan)
                c.setLineWidth(2)
                c.roundRect(cred_x, box_y, cred_width, box_height, 
                           0.2 * cm, fill=0, stroke=1)
                
                # Company name
                c.setFillColorRGB(*text_dark)
                c.setFont("Helvetica-Bold", 11)
                company_y = box_y + box_height - 0.5 * cm
                
                # RIO&SA in parts with colors
                c.drawString(cred_x + box_padding, company_y, "RIO")
                c.setFillColorRGB(*accent_red)
                c.drawString(cred_x + box_padding + 0.85 * cm, company_y, "&")
                c.setFillColorRGB(*text_dark)
                c.drawString(cred_x + box_padding + 1.15 * cm, company_y, "SA")
                
                c.setFont("Helvetica", 8)
                c.drawString(cred_x + box_padding + 2.2 * cm, company_y, "TELECOMUNICACIONES")
                
                # SSID
                c.setFillColorRGB(*text_dark)
                c.setFont("Helvetica-Bold", 9)
                ssid_y = company_y - 0.6 * cm
                c.drawString(cred_x + box_padding, ssid_y, "■ SSID:")
                
                # SSID value box
                c.setFillColorRGB(0.93, 0.97, 1)
                ssid_box_x = cred_x + box_padding + 1.5 * cm
                c.roundRect(ssid_box_x, ssid_y - 0.15 * cm, 
                           3.5 * cm, 0.4 * cm, 0.1 * cm, fill=1, stroke=0)
                
                c.setFillColorRGB(*text_dark)
                c.setFont("Courier-Bold", 8)
                c.drawString(ssid_box_x + 0.1 * cm, ssid_y, ssid)
                
                # Password
                c.setFillColorRGB(*text_dark)
                c.setFont("Helvetica-Bold", 9)
                pass_y = ssid_y - 0.6 * cm
                c.drawString(cred_x + box_padding, pass_y, "■ Contraseña:")
                
                # Password value box - moved further right
                c.setFillColorRGB(0.93, 0.97, 1)
                pass_box_x = cred_x + box_padding + 2.4 * cm  # Increased from 2.0 to 2.4
                c.roundRect(pass_box_x, pass_y - 0.15 * cm, 
                           2.5 * cm, 0.4 * cm, 0.1 * cm, fill=1, stroke=0)
                
                c.setFillColorRGB(*text_dark)
                c.setFont("Courier-Bold", 8)
                c.drawString(pass_box_x + 0.1 * cm, pass_y, password)
                
                # === WARNING SECTION ===
                warning_y = box_y - 0.15 * cm  # Reduced spacing from 0.2 to 0.15
                warning_height = 1.2 * cm  # Back to original height
                warning_box_y = warning_y - warning_height
                
                # Light red background
                c.setFillColorRGB(0.99, 0.95, 0.95)
                c.roundRect(cred_x, warning_box_y, cred_width, warning_height, 
                           0.15 * cm, fill=1, stroke=0)
                
                # Red border
                c.setStrokeColorRGB(0.86, 0.11, 0.11)
                c.setLineWidth(2)
                c.setStrokeAlpha(0.6)
                c.roundRect(cred_x, warning_box_y, cred_width, warning_height, 
                           0.15 * cm, fill=0, stroke=1)
                c.setStrokeAlpha(1)
                
                # Warning text with proper padding - SMALLER TEXT
                warning_padding = 0.2 * cm  
                c.setFillColorRGB(0.6, 0.11, 0.11)
                c.setFont("Helvetica-Bold", 6)  # Reduced from 7 to 6
                text_y = warning_box_y + warning_height - 0.3 * cm
                c.drawString(cred_x + warning_padding, text_y, "IMPORTANTE:")
                
                c.setFont("Helvetica", 5)  # Reduced from 6 to 5
                text_y -= 0.2 * cm  # Reduced spacing
                
                words = company_text.split()
                current_line = ""
                available_width = cred_width - (2 * warning_padding)
                
                for word in words:
                    test_line = current_line + " " + word if current_line else word
                    if c.stringWidth(test_line, "Helvetica", 5) < available_width:  # Changed to size 5
                        current_line = test_line
                    else:
                        if current_line:
                            c.drawString(cred_x + warning_padding, text_y, current_line)
                            text_y -= 0.18 * cm  # Reduced line spacing from 0.22 to 0.18
                        current_line = word
                        
                if current_line:
                    c.drawString(cred_x + warning_padding, text_y, current_line)
                
                # === RIGHT SECTION: QR CODE ===
                qr_x = sticker_width - card_margin - 4 * cm
                qr_size = 3.3 * cm
                qr_y = card_margin + (card_height - qr_size - 0.5 * cm) / 2 + 0.3 * cm  # Moved up
                
                # QR background
                c.setFillColorRGB(1, 1, 1)
                c.roundRect(qr_x, qr_y, qr_size, qr_size, 0.2 * cm, fill=1, stroke=0)
                
                # QR shadow
                c.setFillColorRGB(0, 0, 0)
                c.setFillAlpha(0.15)
                c.roundRect(qr_x + 0.05 * cm, qr_y - 0.05 * cm, 
                           qr_size, qr_size, 0.2 * cm, fill=1, stroke=0)
                c.setFillAlpha(1)
                
                # QR code
                qr_padding = 0.25 * cm
                c.drawImage(qr_image, 
                           qr_x + qr_padding, 
                           qr_y + qr_padding,
                           width=qr_size - (2 * qr_padding),
                           height=qr_size - (2 * qr_padding))
                
                # QR label
                c.setFillColorRGB(*text_dark)
                c.setFont("Helvetica-Bold", 8)
                label_y = qr_y - 0.35 * cm  # Slightly adjusted
                label_text = "Escanear para conectar"
                label_width = c.stringWidth(label_text, "Helvetica-Bold", 8)
                c.drawString(qr_x + (qr_size - label_width) / 2, label_y, label_text)
                
                # Restore graphics state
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
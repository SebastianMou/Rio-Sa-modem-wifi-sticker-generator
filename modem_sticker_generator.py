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
            
            # Company text
            company_text = ("IMPORTANTE: Equipo propiedad de Rio&Sa Telecomunicaciones. "
                          "En caso de cancelación del servicio, el equipo deberá ser entregado "
                          "al encargado para su debida recepción. Queda estrictamente prohibida "
                          "la venta, préstamo o uso del equipo fuera de la empresa.")
            
            # Create PDF with letter size (carta)
            from reportlab.lib.pagesizes import letter
            page_width, page_height = letter  # 8.5" x 11" = 21.59cm x 27.94cm
            
            # Sticker dimensions (compact size so it fits on the modem/router itself)
            sticker_width = 13 * cm
            sticker_height = 2.5 * cm
            
            # Margins and layout
            margin_x = (page_width - sticker_width) / 2  # Center horizontally
            margin_top = 1 * cm
            margin_bottom = 1 * cm
            sticker_spacing = 0.3 * cm  # Space between stickers
            
            # Calculate stickers per page dynamically based on sticker height
            available_height = page_height - margin_top - margin_bottom
            stickers_per_page = max(1, int((available_height + sticker_spacing) // (sticker_height + sticker_spacing)))
            
            c = canvas.Canvas(output_file, pagesize=letter)
            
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
                
                # ====== RIO&SA COMPACT STICKER DESIGN (13cm x 2.5cm) ======
                # Colors from Rio&Sa logo
                accent_cyan = (0.26, 0.60, 0.88)  # Cyan #4299e1
                accent_red = (1, 0.09, 0.26)  # Red #ff1744
                text_dark = (0.10, 0.10, 0.24)  # Dark text #1a1a3e
                
                # Light gray background
                c.setFillColorRGB(0.94, 0.94, 0.94)  # #f0f0f0
                c.rect(0, 0, sticker_width, sticker_height, fill=1, stroke=0)
                
                # White content card
                card_margin = 0.15 * cm
                card_width = sticker_width - (2 * card_margin)
                card_height = sticker_height - (2 * card_margin)
                
                c.setFillColorRGB(1, 1, 1)
                c.roundRect(card_margin, card_margin, card_width, card_height,
                           0.15 * cm, fill=1, stroke=0)
                
                # Thin cyan accent border around the card
                c.setStrokeColorRGB(*accent_cyan)
                c.setLineWidth(0.75)
                c.roundRect(card_margin, card_margin, card_width, card_height,
                           0.15 * cm, fill=0, stroke=1)
                
                # === LEFT SECTION: LOGO (ROUND/CIRCULAR) ===
                logo_x = card_margin + 0.15 * cm
                logo_size = 1.9 * cm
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
                except Exception:
                    pass
                
                # === RIGHT SECTION: QR CODE ===
                qr_size = 1.9 * cm
                qr_x = sticker_width - card_margin - 0.15 * cm - qr_size
                qr_y = card_margin + (card_height - qr_size) / 2
                
                c.drawImage(qr_image,
                           qr_x,
                           qr_y,
                           width=qr_size,
                           height=qr_size)
                
                # === MIDDLE SECTION: CREDENTIALS + NOTICE ===
                cred_x = logo_x + logo_size + 0.3 * cm
                cred_width = qr_x - cred_x - 0.25 * cm
                
                text_top = card_margin + card_height - 0.35 * cm
                
                # Company name
                c.setFillColorRGB(*text_dark)
                c.setFont("Helvetica-Bold", 7)
                c.drawString(cred_x, text_top, "RIO")
                c.setFillColorRGB(*accent_red)
                c.drawString(cred_x + 0.32 * cm, text_top, "&")
                c.setFillColorRGB(*text_dark)
                c.drawString(cred_x + 0.44 * cm, text_top, "SA")
                c.setFont("Helvetica", 6)
                c.drawString(cred_x + 0.85 * cm, text_top, "Telecomunicaciones")
                
                # SSID
                ssid_y = text_top - 0.38 * cm
                c.setFillColorRGB(*text_dark)
                c.setFont("Helvetica-Bold", 6.5)
                c.drawString(cred_x, ssid_y, "SSID:")
                c.setFont("Courier-Bold", 6.5)
                c.drawString(cred_x + 0.7 * cm, ssid_y, ssid)
                
                # Password
                pass_y = ssid_y - 0.35 * cm
                c.setFillColorRGB(*text_dark)
                c.setFont("Helvetica-Bold", 6.5)
                c.drawString(cred_x, pass_y, "Contraseña:")
                c.setFont("Courier-Bold", 6.5)
                c.drawString(cred_x + 1.5 * cm, pass_y, password)
                
                # Warning / ownership notice (compact, small font)
                c.setFillColorRGB(0.6, 0.11, 0.11)
                c.setFont("Helvetica", 3.8)
                warn_y = pass_y - 0.32 * cm
                
                words = company_text.split()
                current_line = ""
                for word in words:
                    test_line = current_line + " " + word if current_line else word
                    if c.stringWidth(test_line, "Helvetica", 3.8) < cred_width:
                        current_line = test_line
                    else:
                        if current_line:
                            c.drawString(cred_x, warn_y, current_line)
                            warn_y -= 0.15 * cm
                        current_line = word
                if current_line and warn_y > card_margin + 0.1 * cm:
                    c.drawString(cred_x, warn_y, current_line)
                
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
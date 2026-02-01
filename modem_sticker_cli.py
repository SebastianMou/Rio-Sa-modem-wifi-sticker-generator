#!/usr/bin/env python3
"""
Modem Sticker Generator - Command Line Version
Generates modem stickers with SSID, password, QR code, and company information
Author: Rio&Sa Telecomunicaciones
"""

import qrcode
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import random
import string
import argparse
from datetime import datetime
from io import BytesIO
import os


def generate_password(length=8, use_upper=True, use_lower=True, use_numbers=True):
    """Generate a random alphanumeric password"""
    chars = ""
    if use_upper:
        chars += string.ascii_uppercase
    if use_lower:
        chars += string.ascii_lowercase
    if use_numbers:
        chars += string.digits
    
    if not chars:
        chars = string.ascii_letters + string.digits
    
    return ''.join(random.choice(chars) for _ in range(length))


def generate_ssid_number(index, start_number=1000, sequential=True):
    """Generate SSID number (sequential or random)"""
    if sequential:
        return start_number + index
    else:
        return random.randint(1000, 9999)


def create_wifi_qr(ssid, password):
    """Create QR code for WiFi credentials"""
    wifi_string = f"WIFI:T:WPA;S:{ssid};P:{password};;"
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=2,
    )
    qr.add_data(wifi_string)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    img_buffer = BytesIO()
    img.save(img_buffer, format='PNG')
    img_buffer.seek(0)
    
    return img_buffer


def generate_stickers(num_stickers=1, password_length=8, start_number=1000, 
                     sequential=True, output_file=None, use_upper=True, 
                     use_lower=True, use_numbers=True):
    """Generate PDF with modem stickers"""
    
    if output_file is None:
        # Save to Desktop
        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        if not os.path.exists(desktop_path):
            # If Desktop doesn't exist, use home directory
            desktop_path = os.path.expanduser("~")
        output_file = os.path.join(desktop_path, f"stickers_modems_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
    
    print(f"\n{'='*60}")
    print(f"Generando {num_stickers} stickers en hojas carta...")
    print(f"{'='*60}\n")
    
    # Letter page dimensions (carta)
    from reportlab.lib.pagesizes import letter
    page_width, page_height = letter  # 8.5" x 11"
    
    # Sticker dimensions
    sticker_width = 19 * cm
    sticker_height = 5 * cm
    
    # Layout settings
    margin_x = (page_width - sticker_width) / 2
    margin_top = 1 * cm
    sticker_spacing = 0.3 * cm
    stickers_per_page = 5
    
    # Create PDF
    c = canvas.Canvas(output_file, pagesize=letter)
    
    company_text = """Equipo propiedad de Rio&Sa Telecomunicaciones.
    En caso de cancelación del servicio, el equipo deberá ser entregado al encargado para su debida recepción.
    Queda estrictamente prohibida la venta, préstamo o uso del equipo fuera de la empresa."""
    
    credentials_list = []
    
    for i in range(num_stickers):
        # Calculate position on page
        sticker_index_on_page = i % stickers_per_page
        
        # Start new page if needed
        if i > 0 and sticker_index_on_page == 0:
            c.showPage()
        
        # Calculate Y position (top to bottom)
        y_position = page_height - margin_top - (sticker_index_on_page + 1) * sticker_height - (sticker_index_on_page * sticker_spacing)
        
        # Save graphics state and translate
        c.saveState()
        c.translate(margin_x, y_position)
        
        # Generate credentials
        ssid_number = generate_ssid_number(i, start_number, sequential)
        ssid = f"Wi-Fi_Rio&Sa{ssid_number}"
        password = generate_password(password_length, use_upper, use_lower, use_numbers)
        
        credentials_list.append({
            'ssid': ssid,
            'password': password,
            'number': ssid_number
        })
        
        print(f"[{i+1}/{num_stickers}] Generando sticker {sticker_index_on_page + 1}/5 en página {(i // stickers_per_page) + 1}...")
        print(f"  SSID: {ssid}")
        print(f"  Contraseña: {password}")
        
        # Create QR code
        qr_buffer = create_wifi_qr(ssid, password)
        qr_image = ImageReader(qr_buffer)
        
        # QR code position (left side)
        qr_size = 4 * cm
        qr_x = 0.5 * cm
        qr_y = (sticker_height - qr_size) / 2
        c.drawImage(qr_image, qr_x, qr_y, width=qr_size, height=qr_size)
        
        # Text position (right side)
        text_start_x = qr_x + qr_size + 0.5 * cm
        text_width = sticker_width - text_start_x - 0.5 * cm
        
        # Draw border
        c.setStrokeColorRGB(0, 0, 0)
        c.setLineWidth(1)
        c.rect(0.3 * cm, 0.3 * cm, sticker_width - 0.6 * cm, sticker_height - 0.6 * cm)
        
        # Company name
        c.setFont("Helvetica-Bold", 12)
        c.drawString(text_start_x, sticker_height - 0.8 * cm, "Rio&Sa Telecomunicaciones")
        
        # SSID
        c.setFont("Helvetica-Bold", 11)
        c.drawString(text_start_x, sticker_height - 1.4 * cm, f"SSID:")
        c.setFont("Helvetica", 10)
        c.drawString(text_start_x + 0.8 * cm, sticker_height - 1.4 * cm, ssid)
        
        # Password
        c.setFont("Helvetica-Bold", 11)
        c.drawString(text_start_x, sticker_height - 1.9 * cm, f"Contraseña:")
        c.setFont("Helvetica", 10)
        c.drawString(text_start_x + 2 * cm, sticker_height - 1.9 * cm, password)
        
        # Company policy text
        c.setFont("Helvetica", 6)
        text_y = sticker_height - 2.6 * cm
        
        lines = company_text.split('\n')
        for line in lines:
            words = line.split()
            current_line = ""
            for word in words:
                test_line = current_line + " " + word if current_line else word
                if c.stringWidth(test_line, "Helvetica", 6) < text_width:
                    current_line = test_line
                else:
                    if current_line:
                        c.drawString(text_start_x, text_y, current_line)
                        text_y -= 0.25 * cm
                    current_line = word
            if current_line:
                c.drawString(text_start_x, text_y, current_line)
                text_y -= 0.25 * cm
        
        # Restore graphics state
        c.restoreState()
    
    # Save PDF
    c.save()
    
    # Save credentials to text file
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
    
    print(f"\n{'='*60}")
    print(f"✓ ¡Completado exitosamente!")
    print(f"{'='*60}")
    print(f"\nArchivos generados:")
    print(f"  📄 PDF: {output_file}")
    print(f"  📝 Credenciales: {txt_filename}")
    print(f"\nTotal de stickers: {num_stickers}")
    print(f"Tamaño de página: Carta (8.5\" x 11\")")
    print(f"Stickers por página: 5 (19cm x 5cm cada uno)\n")


def main():
    parser = argparse.ArgumentParser(
        description='Generador de Stickers para Módems - Rio&Sa Telecomunicaciones',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  %(prog)s -n 5                    # Genera 5 stickers con configuración por defecto
  %(prog)s -n 10 -l 12             # 10 stickers con contraseñas de 12 caracteres
  %(prog)s -n 20 -s 2000           # 20 stickers comenzando desde Wi-Fi_Rio&Sa2000
  %(prog)s -n 5 --no-upper         # Sin mayúsculas en las contraseñas
  %(prog)s -n 10 -o mis_stickers.pdf   # Guardar con nombre personalizado
        """
    )
    
    parser.add_argument('-n', '--num-stickers', type=int, default=1, metavar='N',
                       help='Número de stickers a generar (default: 1)')
    parser.add_argument('-l', '--password-length', type=int, default=8, metavar='N',
                       help='Longitud de la contraseña (default: 8)')
    parser.add_argument('-s', '--start-number', type=int, default=1000, metavar='N',
                       help='Número inicial para SSID (default: 1000)')
    parser.add_argument('-o', '--output', type=str, metavar='FILE',
                       help='Nombre del archivo PDF de salida')
    parser.add_argument('--no-sequential', action='store_true',
                       help='Usar números aleatorios en vez de secuenciales')
    parser.add_argument('--no-upper', action='store_true',
                       help='No incluir mayúsculas en la contraseña')
    parser.add_argument('--no-lower', action='store_true',
                       help='No incluir minúsculas en la contraseña')
    parser.add_argument('--no-numbers', action='store_true',
                       help='No incluir números en la contraseña')
    
    args = parser.parse_args()
    
    # Validate
    if args.num_stickers < 1 or args.num_stickers > 100:
        parser.error("El número de stickers debe estar entre 1 y 100")
    
    if args.password_length < 4 or args.password_length > 16:
        parser.error("La longitud de la contraseña debe estar entre 4 y 16")
    
    if args.no_upper and args.no_lower and args.no_numbers:
        parser.error("Debes incluir al menos un tipo de carácter en la contraseña")
    
    # Generate stickers
    generate_stickers(
        num_stickers=args.num_stickers,
        password_length=args.password_length,
        start_number=args.start_number,
        sequential=not args.no_sequential,
        output_file=args.output,
        use_upper=not args.no_upper,
        use_lower=not args.no_lower,
        use_numbers=not args.no_numbers
    )


if __name__ == "__main__":
    main()
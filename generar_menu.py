import argparse
import os
import smtplib
import ssl
import sys
from email.message import EmailMessage
from pathlib import Path

from dotenv import load_dotenv
from fpdf import FPDF

BASE_DIR = Path(__file__).resolve().parent
PDF_PATH = BASE_DIR / "menu_semanal_dieta_antiinflamatoria.pdf"
TITLE = "Menú Semanal de Dieta Antiinflamatoria"

# Edita aquí el menú: día, comida y cena.
MENU = [
    ('Lunes', 'Arroz integral con verduras salteadas y huevo bien hecho', 'Crema de calabacín + Merluza bien hecha a la plancha + ensalada de tomate y bonito'),
    ('Martes', 'Lentejas estofadas con zanahoria, cebolla y pimiento', 'Crema de calabacín + pinchito pavo a la plancha+patata asada'),
    ('Miércoles', 'Lentejas estofadas con zanahoria, cebolla y pimiento', 'Pizza'),
    ('Jueves', 'Pasta integral con salsa de tomate casera y berenjena, pimiento, cebolla', 'Dorada al horno'),
    ('Viernes', 'Pasta integral con salsa de tomate casera y berenjena, pimiento, cebolla', 'Hamburguesa'),
    ('Sábado', 'Guiso de lentejas con calabaza y zanahoria', 'Arroz integral con pollo y verduras'),
    ('Domingo', 'Quinoa o arroz integral con verduras y huevo bien hecho', 'Ensalada grande con sobras bien conservadas de la semana'),
]

BATIDOS = [
    ('Green Power', 'brócoli, espinacas, jengibre, manzana verde, limón, agua'),
    ('Antioxidante Morado', 'arándanos, plátano, leche de avena y semillas de chía'),
    ('Digestivo', 'piña, pepino, jengibre, menta, agua de coco'),
    ('Refrescante', 'sandía, menta, lima y agua fría'),
    ('Energético', 'plátano, leche vegetal, avena, canela'),
]

# Lista manual: se ordena y se eliminan duplicados al generar el PDF.
COMPRA = [
    'cebolla', 'berenjena', 'kit ensalada: 2 tomates, lechuga, esparragos', 'merluza',
    'tomate casero?', 'Dorada/Lubina', 'hamburguesas', 'tomate',
    'lechuga', 'pan burguer', 'brócoli', 'espinacas',
    'jengibre', 'manzana verde', 'limón',
]


def escribir_seccion(pdf, titulo, lineas):
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 8, titulo, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=12)
    for linea in lineas:
        pdf.multi_cell(0, 8, linea, new_x="LMARGIN", new_y="NEXT")


def generar_pdf(ruta=PDF_PATH):
    pdf = FPDF()
    pdf.set_title(TITLE)
    pdf.set_page_background((240, 248, 255))
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, TITLE, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)
    escribir_seccion(pdf, "Menú de la semana", (
        f"{dia} - {momento}: {plato}"
        for dia, comida, cena in MENU
        for momento, plato in (("Comida", comida), ("Cena", cena))
    ))
    pdf.ln(8)
    escribir_seccion(pdf, "Batidos recomendados", (
        f"{nombre}: {ingredientes}" for nombre, ingredientes in BATIDOS
    ))
    pdf.add_page()
    escribir_seccion(pdf, "Lista de la compra", (
        f"- {producto}" for producto in sorted(set(COMPRA))
    ))
    pdf.output(ruta)


def enviar_email(ruta=PDF_PATH):
    load_dotenv(BASE_DIR / ".env")
    usuario = os.getenv("email_user")
    clave = os.getenv("email_pass")
    destinatario = os.getenv("email_user")
    if not all((usuario, clave, destinatario)):
        raise ValueError("Configura email_user, email_pass y email_to en .env.")

    mensaje = EmailMessage()
    mensaje["Subject"] = TITLE
    mensaje["From"] = os.getenv("email_from") or usuario
    mensaje["To"] = destinatario
    mensaje.set_content("Adjunto el menú semanal con la lista de la compra.")
    mensaje.add_attachment(Path(ruta).read_bytes(), maintype="application",
                           subtype="pdf", filename="menu_semanal.pdf")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30,
                         context=ssl.create_default_context()) as smtp:
        smtp.login(usuario, clave)
        smtp.send_message(mensaje)


def main():
    parser = argparse.ArgumentParser(description="Genera y envía el menú semanal.")
    parser.add_argument("--solo-pdf", action="store_true", help="No envía correo.")
    args = parser.parse_args()
    try:
        generar_pdf()
        print(f"PDF generado: {PDF_PATH}")
        if not args.solo_pdf:
            enviar_email()
            print("Correo enviado correctamente.")
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import generar_menu as menu


class TestMenu(unittest.TestCase):
    def test_generar_pdf(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "menu.pdf"
            menu.generar_pdf(ruta)
            self.assertTrue(ruta.read_bytes().startswith(b"%PDF-"))
            self.assertTrue(ruta.read_bytes().rstrip().endswith(b"%%EOF"))

    def test_envio_simulado(self):
        variables = {
            "email_user": "usuario@example.com",
            "email_pass": "clave-ficticia",
            "email_to": "destino@example.com",
        }
        with (tempfile.TemporaryDirectory() as carpeta,
              patch.dict(os.environ, variables, clear=True),
              patch.object(menu, "load_dotenv") as cargar,
              patch.object(menu.smtplib, "SMTP_SSL") as smtp):
            ruta = Path(carpeta) / "menu.pdf"
            menu.generar_pdf(ruta)
            menu.enviar_email(ruta)
            cargar.assert_called_once_with(menu.BASE_DIR / ".env")
            cliente = smtp.return_value.__enter__.return_value
            cliente.login.assert_called_once_with(variables["email_user"], variables["email_pass"])
            smtp.assert_called_once()
            self.assertEqual(smtp.call_args.args, ("smtp.gmail.com", 465))
            self.assertEqual(smtp.call_args.kwargs["timeout"], 30)
            cliente.send_message.assert_called_once()
            mensaje = cliente.send_message.call_args.args[0]
            self.assertEqual(mensaje["To"], variables["email_to"])
            self.assertEqual(mensaje["From"], variables["email_user"])
            adjunto = next(mensaje.iter_attachments())
            self.assertEqual(adjunto.get_content_type(), "application/pdf")
            self.assertEqual(adjunto.get_filename(), "menu_semanal.pdf")
            self.assertEqual(adjunto.get_payload(decode=True), ruta.read_bytes())

    def test_configuracion_incompleta(self):
        with (patch.dict(os.environ, {}, clear=True),
              patch.object(menu, "load_dotenv"),
              patch.object(menu.smtplib, "SMTP_SSL") as smtp):
            with self.assertRaisesRegex(ValueError, "Configura"):
                menu.enviar_email()
            smtp.assert_not_called()

    def test_solo_pdf(self):
        with (patch("sys.argv", ["generar_menu.py", "--solo-pdf"]),
              patch.object(menu, "generar_pdf") as generar,
              patch.object(menu, "enviar_email") as enviar,
              redirect_stdout(StringIO())):
            self.assertEqual(menu.main(), 0)
            generar.assert_called_once()
            enviar.assert_not_called()

    def test_error_envio(self):
        with (patch("sys.argv", ["generar_menu.py"]),
              patch.object(menu, "generar_pdf"),
              patch.object(menu, "enviar_email", side_effect=OSError("Sin conexión")),
              redirect_stdout(StringIO()), redirect_stderr(StringIO()) as errores):
            self.assertEqual(menu.main(), 1)
            self.assertIn("Sin conexión", errores.getvalue())


if __name__ == "__main__":
    unittest.main()

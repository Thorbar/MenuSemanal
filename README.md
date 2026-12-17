# MenuSemanal

Programa en Python para generar un PDF A4 con el menú semanal, los batidos y la lista manual de la compra, y enviarlo como adjunto por Gmail.

## Requisitos

- Python 3.11 o superior.
- Para enviar correo: cuenta Gmail y sus credenciales SMTP.
- No se necesita una cuenta ni conexión a Internet para generar el PDF una vez instaladas las dependencias.

## Instalación en Windows (PowerShell / terminal de Visual Studio Code)

Abre la carpeta `MenuSemanal` y ejecuta:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

El entorno virtual evita conflictos entre la biblioteca antigua `fpdf` (PyFPDF) y `fpdf2`, que comparten el nombre de importación `fpdf`. Si ya tenías un entorno virtual con PyFPDF, crea uno nuevo limpio en vez de instalar ambas bibliotecas juntas.

### Configuración del correo

Si conservas el `.env` de tu proyecto anterior, cópialo localmente a esta carpeta y añade `email_to` con el destinatario. Si empiezas desde cero:

```powershell
Copy-Item .env.example .env
```

Abre `.env` y completa:

```dotenv
email_user=tu_cuenta@gmail.com
email_pass=tu_contraseña_de_aplicacion
email_from=tu_cuenta@gmail.com
email_to=correo_destinatario@example.com
```

`email_from` es opcional: si está vacío, se utiliza `email_user` como remitente. El destinatario ya no está escrito directamente en el código. Mantén el archivo `.env` en tu ordenador; este ZIP no lo incluye. Utiliza una contraseña de aplicación y, si compartiste credenciales reales en el ZIP anterior, revócalas y reemplázalas por otras.

## Uso

Generar **sin enviar ningún correo** (recomendado para comprobarlo primero):

```powershell
.\.venv\Scripts\python.exe generar_menu.py --solo-pdf
```

Generar y enviar por correo:

```powershell
.\.venv\Scripts\python.exe generar_menu.py
```

El PDF se guarda junto al script, independientemente de dónde se ejecute. Si falla el envío, el PDF permanece disponible y el programa muestra el error. El PDF incluido en el ZIP es un ejemplo real generado con esta versión.

En Linux/macOS, el ejecutable del entorno es `.venv/bin/python` después de crear el entorno con `python3 -m venv .venv`.

## Cambiar el menú

Editar únicamente los bloques al principio de `generar_menu.py`:

- `MENU`: un registro por día, formado por el nombre del día, comida y cena, en ese orden.
- `BATIDOS`: nombre e ingredientes.
- `COMPRA`: productos manuales. La lista se ordena y se eliminan automáticamente los duplicados exactos.

No se calcula automáticamente la lista de la compra a partir del menú; se conserva el comportamiento del programa original. Se recomienda usar caracteres compatibles con la fuente estándar Helvetica (incluidos los acentos del menú actual).

## Estructura

```text
MenuSemanal/
├── generar_menu.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── menu_semanal_dieta_antiinflamatoria.pdf
└── tests/
    └── test_menu.py
```

## Pruebas

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Se comprueba la generación del PDF, el envío simulado con su adjunto, la configuración incompleta, el modo `--solo-pdf` y el comportamiento ante errores. Las pruebas no acceden a Gmail ni envían correos reales.

## Cambios de la versión optimizada

- Se conserva íntegramente el contenido original de los 7 días, los 5 batidos y los 15 productos mostrados en la lista de la compra. Se mantiene el diseño original sobrio, con el fondo azul pálido extendido a todas las páginas.
- Se centraliza el formato de las secciones para evitar repetir las mismas instrucciones de PDF.
- Se agrupan las comidas y cenas por día para facilitar la edición.
- Se cambia el salto de página basado en espacio vacío por un salto explícito antes de la compra.
- Se elimina la ruta fija de Windows y se utiliza una ruta relativa a la ubicación del propio script.
- Se eliminan las cuatro fuentes TTF y dos archivos de caché de fuentes que no se usaban, empleando la fuente estándar Helvetica del PDF.
- Se actualiza a `fpdf2` con sus parámetros modernos, y se fijan las dos dependencias directas en `requirements.txt`.
- Se separa la generación del PDF de su envío. Importar el script no ejecuta ninguna tarea ni genera correos.
- Se añade el modo `--solo-pdf`, configuración por `.env`, conexión SMTP con validación TLS y tiempo límite de 30 segundos, y gestión de errores con código de salida distinto de cero cuando se produce un fallo.
- Se protege `.env` mediante `.gitignore`, que también excluye entornos virtuales, cachés y el PDF regenerable. El ZIP de entrega no contiene credenciales.
- Se añaden pruebas automáticas sin servicios externos.

### Verificación

Probado con Python 3.12 y las versiones de las dependencias de `requirements.txt`. El PDF generado tiene dos páginas A4, sin pérdida del texto del original. Se ha comprobado el fondo en ambas páginas y el adjunto mediante SMTP simulado. El envío real con Gmail queda pendiente de probar con tus credenciales locales.

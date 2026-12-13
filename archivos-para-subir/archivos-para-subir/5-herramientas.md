# Misión 5. Las herramientas

## 1. Comparación de 3 opciones

- **A. Python con GitHub Actions** (catálogo): un script de Python que GitHub ejecuta cada 5 minutos; lee el correo de Gmail por IMAP, cuenta páginas con `pypdf`, genera la cotización con `fpdf2` y guarda los pedidos en CSV dentro del mismo repositorio.
- **B. Google Apps Script** (catálogo, útil para el caso 18): script ligado a una hoja de Google que lee Gmail cada 5 minutos y usa Sheets, Drive y Docs.
- **C. Power Automate** con cuenta institucional (catálogo, útil para el caso 18): flujo «cuando llega un correo» en Outlook, con Excel en OneDrive.
- *Descartada antes de calificar:* Zapier, porque el plan gratis solo permite flujos de 2 pasos y aquí hay más de 10.

Calificación del 1 al 5, multiplicada por el peso.

| Criterio | Peso | A. Python + Actions | B. Apps Script | C. Power Automate |
|---|---|---|---|---|
| Cumple la restricción del caso (rangos color/B/N con precios distintos) | 3 | 5 -> 15 | 4 -> 12 | 3 -> 9 |
| Corre en la nube, sin mi computadora encendida | 3 | 4 -> 12 | 5 -> 15 | 5 -> 15 |
| Tiene el disparador que necesito (correo con PDF) | 3 | 3 -> 9 | 4 -> 12 | 5 -> 15 |
| La sabemos usar o aprender en el tiempo del proyecto | 2 | 5 -> 10 | 3 -> 6 | 3 -> 6 |
| Es gratis o su versión de prueba alcanza | 1 | 4 -> 4 | 5 -> 5 | 2 -> 2 |
| Se puede exportar y guardar en el repositorio | 1 | 5 -> 5 | 4 -> 4 | 3 -> 3 |
| **Propio del caso:** cuenta bien las páginas de cualquier PDF y no lleva HTML ni interfaz | 3 | 5 -> 15 | 3 -> 9 | 1 -> 3 |
| **Total ponderado** | | **70** | **63** | **53** |

Por qué cada calificación baja:

- **A** no tiene disparador «al llegar correo»: revisa el buzón cada 5 minutos y GitHub puede retrasar esos horarios en momentos de carga (por eso los requisitos piden la cotización en menos de 20 minutos). Necesita una contraseña de aplicación de Gmail, que se guarda en GitHub Secrets.
- **B** no trae lector de PDF: habría que contar páginas leyendo la estructura del archivo a mano, y falla con PDF comprimidos. Su forma cómoda de armar documentos usa HTML. El equipo no domina JavaScript.
- **C** no tiene conector estándar para contar páginas de un PDF (Encodian y HTTP son premium) y armar la lógica de rangos con expresiones del flujo es muy difícil de probar.

**Elegimos A (Python con GitHub Actions)**: sacó el puntaje más alto, es el lenguaje que el equipo conoce, `pypdf` cuenta las páginas de cualquier PDF y todo (código, datos y ejecuciones) vive en el mismo repositorio.

## 2. Ficha del stack

| Pieza | Tipo | Versión exacta | Qué hace en mi proyecto | Qué otra opción descarté y por qué |
|---|---|---|---|---|
| Python | Lenguaje de programación | **3.12.16** en la nube (fijada en `.github/workflows/flujo.yml` y `pruebas.yml`). En la computadora del equipo (Windows) se probó con la versión que muestra `python --version`: ________ | Todo el código de `/flujo` y `/pruebas` | JavaScript con Apps Script: el equipo no lo domina |
| GitHub Actions | Servicio o API | Runner `ubuntu-24.04`; `actions/checkout@v4`, `actions/setup-python@v5`, `actions/upload-artifact@v4` | Ejecuta el flujo cada 5 minutos, el reporte a las 8:00 y las pruebas con cada push | Apps Script: ver la matriz |
| pypdf | Librería | 7.1.1 (`requirements.txt`) | Cuenta las páginas del PDF del cliente y detecta PDF dañados | Contar `/Type /Page` a mano: falla con PDF comprimidos |
| fpdf2 | Librería | 2.9.0 (`requirements.txt`) | Genera la cotización en PDF sin usar HTML | ReportLab: más grande y más difícil para una tabla sencilla |
| tzdata | Librería | 2026.6, **solo en Windows** (`requirements.txt`: `tzdata==2026.6; sys_platform == "win32"`). En Linux/Actions `zoneinfo` usa la base de zonas del sistema y no se instala | Base de datos de zonas horarias para `ZoneInfo("America/Mexico_City")` | Fijar UTC-6 a mano: no sigue los cambios oficiales de zona (IANA) |
| Gmail por IMAP y SMTP | Servicio o API | IMAP4 sobre SSL (puerto 993) y SMTP sobre SSL (puerto 465) | Lee la bandeja del **buzón exclusivo de pruebas** y envía cotizaciones, errores y avisos | API de Gmail con OAuth: más pasos de configuración para el mismo resultado |
| imaplib, smtplib, email, csv, hashlib, zoneinfo | Librería | Biblioteca estándar de Python 3.12.16 | Correo, adjuntos, CSV, huella de ids (privacidad) y hora de Ciudad de México | Paquetes externos: no hacen falta |
| unittest | Framework | Biblioteca estándar de Python 3.12.16 | 34 pruebas automáticas en `/pruebas` | pytest: sería otra dependencia más |
| GitHub Secrets | Servicio o API | — | Guarda `GMAIL_USUARIO`, `GMAIL_CONTRASENA_APP`, `CORREO_OPERADOR` y `REMITENTES_PRUEBA` | Credenciales en texto plano: inseguro en el repositorio |

### Formatos de archivo

| Formato | Dónde | Para qué |
|---|---|---|
| CSV (UTF-8, con encabezado) | `datos/config.csv`, `precios.csv`, `pedidos.csv`, `cola.csv`, `bitacora.csv` | Configuración, precios y registros del flujo; se abren en Excel y se ven en GitHub |
| PDF | Entrada: adjunto del cliente (`archivos/pedidos/<folio>.pdf`, `datos-prueba/*.pdf`). Salida: `Cotizacion-<folio>.pdf` | El cliente manda su archivo; el sistema responde la cotización en PDF |
| YAML | `.github/workflows/flujo.yml`, `pruebas.yml` | Disparadores, versión de Python y pasos en GitHub Actions |
| Markdown | `README.md`, `2-negocio.md` … `7-calidad.md`, `datos-prueba/correos-de-prueba.md` | Documentación de cada misión y diagramas Mermaid |
| Texto plano (`.txt`, `.py`) | `requirements.txt`, `flujo/*.py`, `pruebas/*.py`; salida `resultado-pruebas.txt` en Actions | Dependencias, código y evidencia de las pruebas |
| Correo RFC 822 / MIME | Lo que llega por IMAP y sale por SMTP | Pedidos, cotizaciones y avisos |

## 3. Decisiones de diseño

### D1. Persistencia: CSV dentro del repositorio

| | |
|---|---|
| **Problema** | Actions borra el servidor al terminar cada ejecución; pedidos, cola y bitácora deben sobrevivir entre vueltas. |
| **Opciones** | (a) CSV en `datos/` con commit al final de cada ejecución. (b) Google Sheets por API. (c) Base de datos en la nube (SQLite en un almacén externo, Firebase, etc.). |
| **Elección** | (a) CSV con commit. |
| **Por qué** | No necesita otra cuenta ni otra credencial; cada cambio queda con fecha en el historial; se prueba con una carpeta temporal (las pruebas no tocan internet). |
| **Consecuencias y límites** | **Privacidad:** el repositorio es público, así que todo lo que se guarda se publica. Por eso la bitácora solo guarda fecha, *huella* SHA-256 del Message-ID, tipo y resultado (sin remitente), los ids de `pedidos.csv` también son huellas y `REMITENTES_PRUEBA` limita el flujo al buzón y remitentes de prueba. Para clientes reales habría que usar un repositorio privado o (b). **Concurrencia:** dos ejecuciones podrían pisarse; se evita con `concurrency: flujo-imprenta` (una a la vez) y `git pull --rebase` antes del push. **Escala:** cada vuelta reescribe el CSV completo; sirve para cientos de pedidos, no para miles. |

### D2. Interpretación de rangos: parser de etiquetas en el cuerpo del correo

| | |
|---|---|
| **Problema** | El cliente debe indicar qué páginas van a color y cuáles en B/N (restricción del caso). |
| **Opciones** | (a) Leer etiquetas libres en el texto (`Color: 1-3, 8`, `B/N: el resto`, `todas`, `9-fin`). (b) Entrada estructurada: formulario o plantilla con una casilla por página. (c) Detectar el color analizando cada página del PDF. |
| **Elección** | (a) Parser de etiquetas (`rangos.py`: `leer_instrucciones`, `parsear_rangos`, `asignar_paginas`). |
| **Por qué** | El cliente solo escribe un correo (no hay HTML ni interfaz, que el proyecto no pide); (c) cobraría a color una página con un logo pequeño aunque el cliente la quiera en B/N. |
| **Consecuencias** | **Errores:** si una página está en los dos tipos, no existe en el PDF, el rango está al revés o no hay ninguna indicación, no se cotiza y se responde qué corregir (RF4). **Páginas no indicadas:** si el cliente nombra solo un tipo, las demás van al otro; si nombra ambos y sobran páginas, se cotizan en B/N y la cotización lo dice en una nota (P4). El costo: el parser tiene que aceptar variantes («págs.», guion largo, «y», «a») y se cubre con 23 pruebas de lógica. |

### D3. Confirmación y programación: respuesta por correo + sondeo cada 5 minutos

| | |
|---|---|
| **Problema** | Saber cuándo llega un pedido o una confirmación sin que nadie ejecute nada. |
| **Opciones** | (a) Sondeo: Actions con `cron` cada 5 min que lee IMAP. (b) Disparador por evento: Gmail push (Pub/Sub) o webhook que llame a `workflow_dispatch`. (c) Confirmación con botón/enlace en una página web. |
| **Elección** | (a) sondeo, y la confirmación es la respuesta del cliente con la palabra CONFIRMO en el mismo hilo. |
| **Por qué** | (b) necesita un proyecto de Google Cloud y un servidor público que reciba el evento; (c) exige HTML. Responder un correo es lo que el cliente ya sabe hacer. |
| **Consecuencias** | **Latencia:** entre 0 y 5 minutos más el retraso de Actions en horas de carga (por eso el requisito es «menos de 20 minutos» y se mide en `7-calidad.md`). **Reintentos:** si una vuelta falla, la siguiente vuelve a leer los correos que no están en la bitácora; si falla el aviso al operador, la cola queda con `aviso = REINTENTAR` y se reenvía en la siguiente vuelta. **Seguridad:** solo el correo que pidió la cotización puede confirmarla; otra cuenta queda `RECHAZADO` y no cambia el pedido. |

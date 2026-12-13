# Kora
## Imprenta y Papelería El Folio · Caso 18

**Proceso automatizado:** cada pedido que llega por correo con un PDF adjunto se cotiza solo, según cuántas páginas van a color y cuántas en blanco y negro (el cliente las indica por rangos), el acabado y las copias. El cliente recibe la cotización en PDF y, cuando responde **CONFIRMO**, el trabajo pasa a la cola de impresión y el operador recibe el aviso con el archivo.

**Cómo está hecho:** Python 3.12.16 que corre en GitHub Actions cada 5 minutos, sin HTML ni páginas web. El código está en [`/flujo`](flujo), los datos en [`/datos`](datos) y las pruebas en [`/pruebas`](pruebas).

| Integrante | Cuenta de GitHub | Parte |
|---|---|---|
| Ana Fernanda Loera Mendoza | `7ernandit-collab` | Negocio y planos · leer y cotizar (`rangos.py`, `cotizacion.py`, `pdf_utils.py`) |
| Yahir Obed Martinez Ortiz | `ObedOrtiz01` (también `YahirObed01`) | Requisitos, herramientas y calidad · correo, cola y reporte (`main.py`, `correo.py`, `datos.py`, `textos.py`, workflows) |

**Video de 2 minutos (prueba de principio a fin):** PEGAR_AQUI_LA_LIGA_DEL_VIDEO

**Tareas y avance:** [Issues por misión](../../issues) · [Hitos](../../milestones) · Tablero: PEGAR_AQUI_LA_LIGA_DEL_TABLERO

**Privacidad:** el repositorio es público y solo contiene datos simulados. El flujo usa un buzón exclusivo de pruebas, atiende solo a los remitentes de prueba (`REMITENTES_PRUEBA`) y la bitácora no guarda remitentes ni ids reales de correo (ver [7-calidad.md](7-calidad.md), H1).

| Misión | Archivo |
|---|---|
| 1. Arranque | Este README, issues e hitos |
| 2. El negocio | [2-negocio.md](2-negocio.md) |
| 3. Requisitos | [3-requisitos.md](3-requisitos.md) |
| 4. Planos | [4-planos.md](4-planos.md) |
| 5. Herramientas | [5-herramientas.md](5-herramientas.md) |
| 6. Flujo | [6-flujo.md](6-flujo.md) |
| 7. Calidad | [7-calidad.md](7-calidad.md) |

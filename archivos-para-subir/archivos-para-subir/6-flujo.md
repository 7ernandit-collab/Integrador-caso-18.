# Misión 6. Prueba de funcionamiento

## Diagrama del flujo

```mermaid
flowchart TD
    D1[/"1. Disparador: GitHub Actions cada 5 minutos"/] --> RA["1b. Reintentar avisos al operador pendientes (cola.aviso = REINTENTAR)"]
    RA --> P2["2. Leer por IMAP los correos de los últimos 7 días cuya huella no esté en datos/bitacora.csv"]
    P2 --> Q0{"¿Correo automático o anterior a procesar_desde?"}
    Q0 -- Sí --> IGN["Registrar IGNORADO (solo huella del id, sin remitente)"]
    Q0 -- No --> QP{"2b. ¿Remitente en REMITENTES_PRUEBA?"}
    QP -- No --> IGN
    QP -- Sí --> Q1{"12. ¿Responde a una cotización (folio en el asunto o In-Reply-To) y no trae PDF?"}

    Q1 -- No: pedido nuevo --> P3{"3. ¿Trae exactamente un PDF?"}
    P3 -- No --> ERR
    P3 -- Sí --> P4["4. Contar páginas del PDF (pypdf)"]
    P4 --> P5["5. Leer del cuerpo: Color, Blanco y negro, Acabado, Copias, Nombre"]
    P5 --> P6["6. Asignar cada página a color o B/N (restricción: rangos, «todas», «el resto»)"]
    P6 --> Q7{"7. ¿Hay errores? PDF dañado, página inexistente, página en los dos tipos, acabado o copias inválidos, sin rangos"}
    Q7 -- Sí --> ERR["Responder al cliente qué corregir y registrar ERROR"]
    Q7 -- No --> P8["8. Calcular total con datos/precios.csv color × $ + B/N × $ + acabado, por copias"]
    P8 --> P9["9. Generar cotización en PDF (fpdf2)"]
    P9 --> P10["10. Guardar PDF del cliente en archivos/pedidos/ y renglón en datos/pedidos.csv (COTIZADO, vence en 7 días)"]
    P10 --> P11["11. Responder por SMTP con desglose + PDF y registrar COTIZADO"]

    Q1 -- Sí --> QR{"12b. ¿Lo manda el mismo correo que pidió la cotización?"}
    QR -- No --> RECH["Registrar RECHAZADO; el pedido no cambia"]
    QR -- Sí --> Q13{"13. ¿Qué dice el cliente?"}
    Q13 -- CANCELAR --> CAN["Estado CANCELADO y avisar"]
    Q13 -- Otra cosa --> REC["Recordar cómo confirmar"]
    Q13 -- CONFIRMO --> Q14{"¿Sigue COTIZADO y vigente?"}
    Q14 -- "Ya confirmado / vencido" --> AV["Avisar al cliente; no se duplica"]
    Q14 -- Sí --> P14["14. Estado CONFIRMADO y renglón en datos/cola.csv con turno"]
    P14 --> P15["15. Aviso al operador con el PDF adjunto, rangos de color/B/N, acabado y copias + turno al cliente (si falla: aviso = REINTENTAR)"]

    P11 & ERR & CAN & REC & AV & P15 & IGN & RECH --> G["16. Commit de datos/ y archivos/ al repositorio"]

    D2[/"Disparador diario 8:00 (14:00 UTC)"/] --> R["Reporte al encargado: cotizados, confirmados, errores, cola pendiente"]
```

## Cómo se pone en marcha (una sola vez)

1. Crear una cuenta de Gmail **exclusiva para las pruebas de la imprenta** (no personal ni escolar, sin suscripciones ni otros correos) y activarle la verificación en dos pasos.
2. En esa cuenta: *Gestionar tu cuenta de Google > Seguridad > Contraseñas de aplicaciones*, crear una llamada «imprenta» y copiar los 16 caracteres.
3. En el repositorio: *Settings > Secrets and variables > Actions > New repository secret* y crear:
   - `GMAIL_USUARIO`: el correo de la imprenta
   - `GMAIL_CONTRASENA_APP`: la contraseña de aplicación
   - `CORREO_OPERADOR`: el correo que recibe la cola y el reporte
   - `REMITENTES_PRUEBA`: las cuentas que mandan los correos de prueba, separadas por coma (solo esas se atienden; las demás se ignoran sin guardar sus datos)
4. En *Settings > Actions > General > Workflow permissions* elegir **Read and write permissions** (para que el flujo guarde `datos/`).
5. En `datos/config.csv` poner en `procesar_desde` la fecha y hora desde la que se atienden correos (el momento en que empieza a usarse el buzón de pruebas).
6. En la pestaña *Actions*, abrir «Flujo imprenta caso 18» y pulsar *Run workflow* una vez para comprobar que entra al correo. A partir de ahí corre solo cada 5 minutos.
7. Desde las cuentas de `REMITENTES_PRUEBA` mandar los correos de [datos-prueba/correos-de-prueba.md](datos-prueba/correos-de-prueba.md). Nadie toca nada.

**Privacidad.** El repositorio es público: en `datos/` solo se guardan datos simulados. La bitácora guarda fecha, huella del id, tipo y resultado (nunca el remitente) y `pedidos.csv` guarda ids como huella. Los PDF de `archivos/pedidos/` son los de `datos-prueba/`.

Para correr las pruebas en la computadora: `pip install -r requirements.txt` y `PYTHONPATH=flujo python -m unittest discover pruebas -v` (en Windows: `set PYTHONPATH=flujo` antes).

## Archivos

| Archivo | Qué hace |
|---|---|
| `flujo/main.py` | Punto de entrada: `revisar` (pedidos y confirmaciones) y `reporte` |
| `flujo/rangos.py` | Restricción del caso: lee las indicaciones y reparte páginas entre color y B/N |
| `flujo/cotizacion.py` | Calcula el total, busca el acabado y valida las copias |
| `flujo/pdf_utils.py` | Cuenta páginas del PDF y genera la cotización en PDF |
| `flujo/correo.py` | Lee Gmail por IMAP y envía por SMTP |
| `flujo/textos.py` | Textos de los correos, quitar texto citado, entender CONFIRMO/CANCELAR |
| `flujo/datos.py` | Lee y escribe los CSV de `datos/` |
| `datos/*.csv` | Configuración, precios, pedidos, cola de impresión y bitácora |
| `pruebas/test_logica.py` | 23 pruebas de rangos, cotización, PDF y textos |
| `pruebas/test_flujo.py` | 11 pruebas del flujo completo (P1–P20) con un Gmail de mentira y datos temporales propios, sin leer `datos/` del repositorio |
| `.github/workflows/flujo.yml` | Disparadores en la nube y commit de los datos |
| `.github/workflows/pruebas.yml` | Corre las pruebas con cada push o con *Run workflow* y guarda la salida en `resultado-pruebas.txt` |
| `requirements.txt` | Versiones fijas de pypdf, fpdf2 y tzdata (esta solo en Windows) |

## Video

**Liga al video de 2 minutos:** PEGAR_AQUI_LA_LIGA_DEL_VIDEO

Qué se ve, sin que nadie ejecute pasos intermedios: (1) se manda P1 desde una cuenta de prueba; (2) llega la cotización con el PDF; (3) se responde CONFIRMO; (4) aparece el renglón en `datos/cola.csv`; (5) el operador recibe el aviso con el PDF. Se muestran los runs `schedule` de Actions que hicieron cada paso.

## Evidencia de la prueba integral

| Paso | Hora (Gmail o Actions) | Evidencia (run, commit o captura) |
|---|---|---|
| Correo P1 enviado | | |
| Run `schedule` que cotizó | | |
| Cotización recibida por el cliente | | |
| CONFIRMO enviado | | |
| Run `schedule` que confirmó | | |
| Renglón en `datos/cola.csv` (commit) | | |
| Aviso con PDF recibido por el operador | | |

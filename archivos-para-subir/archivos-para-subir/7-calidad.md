# Misión 7. Calidad

## Indicadores antes y después

**Misma tarea en los dos casos:** cotizar los pedidos P1 a P5 de [datos-prueba/correos-de-prueba.md](datos-prueba/correos-de-prueba.md) y contestar al cliente.

- **A mano:** Fernanda hace lo que hace hoy la imprenta (abrir el correo y el PDF, contar páginas, separar color y B/N, calcular con la lista de precios, escribir la respuesta) y Yahir cronometra **desde que abre el correo hasta que envía la respuesta**.
- **Automatizado, de extremo a extremo:** se toma la hora de envío del correo en la cuenta de prueba y la hora en que llega la cotización a esa misma cuenta (las dos de Gmail). Incluye la espera del cron de 5 minutos y el retraso de Actions, no solo los segundos de ejecución.

### Mediciones a mano (5)

| # | Pedido | Inicio (hh:mm:ss) | Fin (hh:mm:ss) | Minutos | ¿Total correcto? | Páginas mal clasificadas |
|---|---|---|---|---|---|---|
| M1 | P1 | | | | | |
| M2 | P2 | | | | | |
| M3 | P3 | | | | | |
| M4 | P4 | | | | | |
| M5 | P5 | | | | | |
| | **Promedio** | | | | **_ de 5** | **_** |

### Mediciones automatizadas de extremo a extremo (5)

| # | Pedido | Correo enviado (hora Gmail) | Cotización recibida (hora Gmail) | Minutos | Run de Actions (#) | ¿Total correcto? | Páginas mal clasificadas |
|---|---|---|---|---|---|---|---|
| A1 | P1 | | | | | | |
| A2 | P2 | | | | | | |
| A3 | P3 | | | | | | |
| A4 | P4 | | | | | | |
| A5 | P5 | | | | | | |
| | **Promedio** | | | | | **_ de 5** | **_** |

### Resumen

| Indicador | Antes (a mano, promedio de 5) | Después (automatizado, promedio de 5) | Cómo se midió |
|---|---|---|---|
| Tiempo por cotización, de extremo a extremo (min) | | | Tablas de arriba |
| Errores (cotizaciones con total o páginas mal) | _ de 5 | _ de 5 | Total y páginas contra la columna «Esperado» de los correos de prueba |
| Propio del caso: páginas mal clasificadas entre color y B/N | | | Páginas de cada tipo en la cotización contra los rangos pedidos |

**Conciliación con la Misión 2:** la estimación inicial era de 8 min por cotización a mano; el promedio medido es ____ min. La diferencia se debe a ________. La cifra de ahorro de [2-negocio.md](2-negocio.md) se actualizó con el valor medido.

## Pruebas de cada requisito

Datos en [datos-prueba/correos-de-prueba.md](datos-prueba/correos-de-prueba.md). Hay dos tipos de prueba y se reportan por separado:

1. **Automáticas con Gmail falso** (sin internet ni datos reales): 34 pruebas en `pruebas/` (23 de lógica + 11 del flujo completo con su propia carpeta `datos/` temporal). Corren solas con cada push en el workflow **Pruebas**, que guarda la salida exacta como artefacto `resultado-pruebas.txt`.
   - Run del workflow Pruebas: #____ (liga: ____________) · Resultado: `Ran 34 tests ... OK`
2. **En la nube con el buzón exclusivo de pruebas**: los correos P1–P20 mandados de verdad; evidencia = run `schedule` de *Flujo imprenta caso 18*, commit de `datos/` y hora de Gmail.

| Prueba | Requisito | Datos de entrada | Esperado | Prueba automática (Gmail falso) | Obtenido en la nube (valor real) | Evidencia (run / commit / captura) | Pasa |
|---|---|---|---|---|---|---|---|
| T1 | RF1 | Correos P1 a P14 | 14 renglones en `datos/bitacora.csv`, ninguno repetido; cada uno en menos de 20 min | `test_rf1_cada_correo_una_vez_en_bitacora` | Renglones: __ · repetidos: __ · latencia máx.: __ min | | |
| T2 | RF2 | tesis-12p, volante-1p, reporte-30p | 12, 1 y 30 páginas | `test_logica` (contar páginas) | __, __, __ | | |
| T3 | RF3 | P1, P3, P5 | Color/B/N: 4/8, 4/26, 2/10 | `test_rf3_paginas_color_y_bn` | __/__, __/__, __/__ | | |
| T4 | RF4 | P7 a P14 | 8 respuestas de error con el motivo correcto; ninguna fila nueva en `pedidos.csv` | `test_rf4_ocho_errores_sin_cotizar` | Errores: __ · filas nuevas: __ | | |
| T5 | RF5 | P1 a P6 | $108, $400, $135, $165, $18, $152 | `test_rf3_rf5_totales_de_p1_a_p6` | $__, $__, $__, $__, $__, $__ | | |
| T6 | RF5 | Cambiar precio color a $5 y mandar P1 | $116 | `test_logica` (precios) | $__ | | |
| T7 | RF6 | P1 | Respuesta con `Cotizacion-C18-XXXX.pdf` en menos de 20 min | `test_rf6_cotizacion_con_pdf` | Archivo: ______ · enviado __:__ → recibido __:__ (__ min) | | |
| T8 | RF7 | P15 (CONFIRMO a P1) | Renglón en `datos/cola.csv` con turno, aviso al operador con el PDF y turno al cliente | `test_rf7_cola_sin_duplicar_y_cancelacion`, `test_rf7_aviso_al_operador_se_reintenta` | Turno: __ · CONFIRMO __:__ → aviso al operador __:__ (__ min) | | |
| T9 | RF7 | P16, P17 y P19 | P16 no crea otro renglón; P17 deja el pedido CANCELADO; P19 (otra cuenta) queda RECHAZADO | `test_rf7_cola_sin_duplicar_y_cancelacion`, `test_rf7_confirmacion_de_otra_cuenta_rechazada` | Renglones en cola: __ · estado P2: ______ · estado P3: ______ | | |
| T10 | RF8 | Reporte de las 8:00 | Conteos iguales a `datos/bitacora.csv` y la cola pendiente | `test_rf8_reporte_diario` | Llegó a las __:__ · conteos: ______ | | |
| T11 | RNF1 | 24 h con las computadoras apagadas | Runs `schedule` cada hora sin fallas | — (solo nube) | Runs: __ · fallidos: __ · de __:__ a __:__ | | |
| T12 | RNF2 | P9, P10 y P1 al mismo tiempo | P1 cotizado; P9 y P10 con su error | `test_rf4_ocho_errores_sin_cotizar` | ______ | | |
| T13 | RNF3 | Agregar `Acabado,Laminado,25` en `datos/precios.csv` y pedir `Acabado: laminado` | Se cotiza con $25 sin tocar el código; `flujo/` sin credenciales | `test_logica` (acabados) | Total: $__ · búsqueda «contrasena»/«@gmail» en `flujo/`: __ resultados | | |
| T14 | RNF4 | P20 desde una cuenta fuera de `REMITENTES_PRUEBA` | IGNORADO sin respuesta; `bitacora.csv` sin «@» ni nombres | `test_rnf4_bitacora_sin_datos_personales`, `test_rnf4_remitente_ajeno_ignorado_sin_respuesta` | «@» en bitácora: __ · respuesta recibida: Sí/No | | |

## Revisión de código

Fernanda revisó los archivos de Yahir (`main.py`, `correo.py`, `datos.py`, `textos.py`, los workflows y `pruebas/test_flujo.py`) y Yahir los de Fernanda (`rangos.py`, `cotizacion.py`, `pdf_utils.py`, `pruebas/test_logica.py`, documentos). Evidencia de la revisión mutua: issue «Misión 7» con los comentarios de cada uno y los commits de corrección de abajo.

| # | Hallazgo | Archivo y función | Corrección | Revisó / corrigió | Commit |
|---|---|---|---|---|---|
| H1 | La bitácora pública guardaba remitentes y Message-ID de correos ajenos a las pruebas | `datos/bitacora.csv`; `flujo/datos.py` → `registrar_bitacora`; `flujo/main.py` → `revisar_correo` | Bitácora sin columna `de`; se guarda la huella SHA-256 del id (`correo.py` → `huella`); filtro `REMITENTES_PRUEBA`; buzón exclusivo de pruebas; datos ajenos borrados del historial | | |
| H2 | Este documento publicaba la dirección de correo usada en la prueba | `7-calidad.md` | Se quitó la dirección; solo se nombran los Secrets | | |
| H3 | Los ids de `pedidos.csv` también eran Message-ID reales | `flujo/main.py` → `atender_pedido_nuevo`; `datos.py` → `buscar_pedido` | Se guardan y comparan huellas | | |
| H4 | `test_flujo.py` copiaba `datos/` real y esperaba 18 ids: fallaba (2 de 30) en cuanto el flujo en la nube agregaba renglones | `pruebas/test_flujo.py` → `setUpClass`, `test_rf1_*`, `test_rf4_*` | Carpeta temporal con `config.csv` y `precios.csv` propios; ya no lee la bitácora del repo | | |
| H5 | Una confirmación desde otra cuenta podía cambiar el estado y mandar el pedido a la cola | `flujo/main.py` → `atender_respuesta` | Se compara el remitente con `pedido["correo"]`; si no coincide, RECHAZADO. Prueba negativa P19 | | |
| H6 | Se marcaba CONFIRMADO y se agregaba a la cola antes de avisar al operador; si fallaba SMTP el aviso se perdía. El aviso de error dentro del `except` podía detener los demás correos | `flujo/main.py` → `atender_respuesta`, `revisar_correo` | Columna `aviso` en `cola.csv` (PENDIENTE/REINTENTAR/ENVIADO), `avisar_operador` y `reintentar_avisos`; el aviso de falla va en su propio `try` | | |
| H7 | La bitácora guardaba `repr(e)`, que puede incluir direcciones de correo | `flujo/main.py` → `revisar_correo` | Solo se guarda el tipo de error; el detalle va al operador por correo | | |
| H8 | `tzdata` estaba en la ficha pero no en `requirements.txt`; Python sin versión de parche | `requirements.txt`, workflows, `5-herramientas.md` | `tzdata==2026.6; sys_platform == "win32"`; Python 3.12.16 en los dos workflows | | |
| H9 | El workflow Pruebas no tenía ejecuciones registradas ni guardaba su salida | `.github/workflows/pruebas.yml` | Disparo manual y en pull request; la salida se guarda como artefacto | | |
| H10 | Texto suelto `` ```[cite: …] `` al final de varios documentos y título sin `#` | `README.md`, `5-herramientas.md`, `7-calidad.md` | Eliminado | | |
| H11 | Comentario que apuntaba a un archivo inexistente (`pruebas/test_rangos.py`) | `flujo/rangos.py` (docstring) | Corregido a `pruebas/test_logica.py` | | |

Comprobaciones generales:

| Revisión | Resultado |
|---|---|
| Lógica repetida en dos o más lugares | No se encontró |
| Archivos o código sin usar | No se encontró |
| Versiones del código = ficha del stack | Sí, después de H8 |
| HTML o interfaz que el proyecto no pide | No hay |
| Contraseñas o datos fijos en el código | No hay contraseñas (van en Secrets). Los precios de `test_logica.py` son datos de prueba |
| Datos personales o ajenos en el repositorio | Corregido en H1–H3 y H7 |

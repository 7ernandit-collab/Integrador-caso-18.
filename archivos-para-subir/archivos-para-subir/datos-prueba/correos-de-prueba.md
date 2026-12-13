# Correos de prueba

Datos inventados. Mándenlos desde las cuentas de prueba del equipo al **buzón exclusivo de pruebas** de la imprenta, con el PDF indicado adjunto. Esas cuentas de prueba deben estar en el Secret `REMITENTES_PRUEBA`; cualquier otra cuenta se ignora sin guardar sus datos.
Precios usados (`datos/precios.csv`): página a color $4, página en B/N $1, engrapado $3, engargolado $30, enmicado $20, empastado $120 (acabado por copia).

## Pedidos válidos

| # | Adjunto | Cuerpo del correo | Esperado |
|---|---|---|---|
| P1 | tesis-12p.pdf | `Color: 1-3, 8` / `Blanco y negro: 4-7, 9-12` / `Acabado: Engargolado` / `Copias: 2` | Cotización $108.00 (4 color, 8 B/N) |
| P2 | volante-1p.pdf | `Color: todas` / `Copias: 100` | Cotización $400.00 |
| P3 | reporte-30p.pdf | `Color: 1, 15-16, 30` / `Acabado: Engrapado` / `Copias: 3` | Cotización $135.00 (el resto en B/N) |
| P4 | reporte-30p.pdf | `Color: 1-5` / `B/N: 6-25` / `Acabado: Empastado` | Cotización $165.00 con nota: páginas 26-30 en B/N |
| P5 | tesis-12p.pdf | `B/N: 1-10` | Cotización $18.00 (11-12 a color) |
| P6 | tesis-12p.pdf | `Color: 1-2; B/N: 3-12; Acabado: enmicado; Copias: 4` (todo en una línea) | Cotización $152.00 |

## Pedidos con errores (el sistema responde qué corregir y no cotiza)

| # | Adjunto | Cuerpo del correo | Esperado |
|---|---|---|---|
| P7 | tesis-12p.pdf | `Color: 1-3` / `Blanco y negro: 3-12` | Error: la página 3 está en los dos |
| P8 | (ninguno) | `Color: 1-3` | Error: no hay PDF |
| P9 | danado.pdf | `Color: 1` | Error: PDF dañado |
| P10 | no-es-pdf.pdf | `Color: 1` | Error: no es PDF |
| P11 | reporte-30p.pdf | `Color: 1, 31-35` | Error: el PDF tiene 30 páginas |
| P12 | tesis-12p.pdf | `Color: 1` / `Acabado: laminado dorado` / `Copias: dos` | Dos errores: acabado y copias |
| P13 | tesis-12p.pdf | `Hola, me lo imprimen por favor` | Error: no indicó color ni B/N |
| P14 | tesis-12p.pdf y volante-1p.pdf | `Color: 1` | Error: un solo PDF por correo |

## Respuestas a cotizaciones (responder al correo de la cotización)

| # | Responder a | Texto | Esperado |
|---|---|---|---|
| P15 | P1 | `CONFIRMO` | Pasa a la cola con turno 1 y el operador recibe el aviso con el PDF |
| P16 | P1 | `confirmo de nuevo` | No se duplica: «ya está en la cola» |
| P17 | P2 | `Mejor cancelen, gracias` | Estado CANCELADO |
| P18 | P3 | `gracias!` | Se le recuerda cómo confirmar; no pasa a la cola |
| P19 | P3 (desde **otra** cuenta de prueba, no la que pidió P3) | `CONFIRMO` | RECHAZADO: el pedido sigue COTIZADO, no entra a la cola |

## Privacidad

| # | Desde | Texto | Esperado |
|---|---|---|---|
| P20 | Una cuenta que **no** está en `REMITENTES_PRUEBA` | Cualquier texto con `volante-1p.pdf` | IGNORADO «Remitente fuera del conjunto de pruebas»; no recibe respuesta y en la bitácora no aparece su correo ni su nombre |

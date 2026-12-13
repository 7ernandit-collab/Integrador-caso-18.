# Misión 2. El negocio

**Cliente:** Imprenta y Papelería El Folio (negocio inventado), un local frente a una universidad que imprime tesis, apuntes, volantes y trabajos escolares, y vende papelería. Recibe pedidos en mostrador y por correo.

## Lienzo de modelo de negocio

| Socios clave | Actividades clave | Propuesta de valor | Relación con clientes | Segmentos de clientes |
|---|---|---|---|---|
| Proveedores de papel y tóner. Servicio técnico de las impresoras. Gmail y GitHub (donde corre el flujo). Paquetería local para entregas. | Recibir pedidos por correo y mostrador. **Cotizar** (contar páginas, separar color y B/N, sumar acabado). Imprimir y dar acabado. Cobrar y entregar. | Impresión rápida y barata donde **solo pagas a color las páginas que de verdad van a color**. Cotización por correo en minutos, a cualquier hora, sin ir al local. | Autoservicio por correo: el cliente manda el PDF, recibe la cotización y confirma con una palabra. Trato personal en mostrador al recoger. | Estudiantes universitarios (tesis, apuntes). Profesores. Pequeños negocios de la zona (volantes, menús, catálogos). |
| | **Recursos clave** | | **Canales** | |
| | Impresoras láser de color y B/N, engargoladora, enmicadora. Cuenta de correo del negocio. Lista de precios (`datos/precios.csv`). Personal de mostrador. | | Correo electrónico (pedidos y cotizaciones). Local físico (pago y entrega). Redes sociales para promoción. | |

| Estructura de costos | Fuentes de ingreso |
|---|---|
| Papel, tóner y refacciones. Renta y luz. Sueldo del personal de mostrador (hoy dedica horas a cotizar correos). Cuenta de Google (gratis o Workspace). | Cobro por página: color más caro que B/N. Cobro por acabado (engrapado, engargolado, enmicado, empastado). Venta de papelería. |

## Cuánto le ahorra la automatización

Hoy, por cada correo con PDF, la persona de mostrador abre el archivo, cuenta las páginas, interpreta los rangos de color, calcula, escribe la respuesta, espera la confirmación y anota el trabajo en la libreta de pendientes.

| Concepto | Valor estimado |
|---|---|
| Tiempo de una cotización a mano (abrir, contar, calcular, contestar) | 8 min |
| Tiempo de registrar la confirmación y pasarla a la cola | 3 min |
| Pedidos por correo a la semana (temporada normal) | 60 |
| **Tiempo a la semana hoy** | 11 min × 60 = **660 min = 11 h** |
| Tiempo a la semana automatizado (solo revisar la cola) | ≈ 1 h |
| **Ahorro** | **≈ 10 h a la semana**; a $55 por hora de mostrador, unos **$550 a la semana (≈ $2,200 al mes)** |

Además del tiempo: deja de haber cobros mal hechos por contar mal las páginas a color, y el cliente recibe su cotización en menos de 20 minutos aunque el local esté cerrado.

> Los 8 y 3 minutos son una estimación inicial. Medición real con cronómetro (promedio de 5 cotizaciones a mano, ver [7-calidad.md](7-calidad.md)): **____ min por cotización**. Con ese valor el tiempo semanal real es ____ min × 60 = ____ min y el ahorro es ____ h/semana.

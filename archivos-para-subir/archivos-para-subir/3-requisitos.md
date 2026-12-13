# Misión 3. Requisitos

Los datos de prueba mencionados están en [datos-prueba/correos-de-prueba.md](datos-prueba/correos-de-prueba.md).

## Requisitos funcionales

| ID | Requisito | Se cumple si... | Prioridad |
|---|---|---|---|
| RF1 | El sistema lee cada correo nuevo que llega a la cuenta de la imprenta, sin que nadie lo abra. | Con los 14 correos de prueba P1 a P14, los 14 quedan registrados en `datos/bitacora.csv` y ninguno se registra dos veces. La latencia se comprueba de extremo a extremo: hora de envío del correo (Gmail del cliente) contra hora del renglón en la bitácora, menos de 20 minutos en cada una de las 5 mediciones de [7-calidad.md](7-calidad.md). | Debe |
| RF2 | El sistema cuenta las páginas del PDF adjunto. | Con tesis-12p, volante-1p y reporte-30p el número de páginas de la cotización es 12, 1 y 30, igual que en el visor de PDF. | Debe |
| RF3 | **(Restricción del caso)** El sistema separa las páginas a color y en blanco y negro según los rangos que escribe el cliente (`Color: 1-3, 8`, `B/N: 4-7`, `todas`, `el resto`); si el cliente solo indica un tipo, las demás páginas van al otro; cada tipo se cobra con su precio. | En P1 cotiza 4 páginas a color y 8 en B/N; en P3 cotiza 4 a color y 26 en B/N; en P5 cotiza 2 a color y 10 en B/N. | Debe |
| RF4 | El sistema valida el pedido y, si tiene errores, responde al cliente qué debe corregir y no lo cotiza. | Cada correo P7 a P14 recibe una respuesta con el error correcto (página en los dos tipos, sin PDF, PDF dañado, página inexistente, acabado o copias inválidos, sin rangos, dos PDF) y ninguno aparece en `datos/pedidos.csv`. | Debe |
| RF5 | El sistema calcula el total: páginas a color × precio color + páginas B/N × precio B/N + acabado, todo por el número de copias, con los precios de `datos/precios.csv`. | Los totales de P1 a P6 son $108, $400, $135, $165, $18 y $152. Si se cambia el precio de color a $5, la siguiente cotización usa $5 sin tocar el código. | Debe |
| RF6 | El sistema envía la cotización en PDF al cliente, en el mismo hilo de su correo, con folio y vigencia. | El cliente de P1 recibe una respuesta con el PDF `Cotizacion-C18-XXXX.pdf`, el desglose y el total. Tiempo de extremo a extremo (hora del correo enviado → hora de la cotización recibida, ambas de Gmail) menor a 20 minutos en las 5 mediciones de [7-calidad.md](7-calidad.md). | Debe |
| RF7 | Cuando el cliente responde CONFIRMO, el pedido pasa a la cola de impresión: se le asigna turno en `datos/cola.csv` y se avisa al operador con el PDF del cliente adjunto. Solo el correo que pidió la cotización puede confirmarla. Una cotización cancelada, vencida o ya confirmada no entra otra vez. Si el aviso al operador falla, se reintenta en la siguiente vuelta. | Con P15 aparece un renglón en `datos/cola.csv` con turno, rangos y acabado, el operador recibe el aviso con el PDF y el cliente su turno; con P16 no se crea otro renglón; con P17 el pedido queda CANCELADO; con P19 (CONFIRMO desde otra cuenta) el pedido sigue COTIZADO. | Debe |
| RF8 | Cada mañana el responsable recibe un reporte con las cotizaciones, confirmaciones y errores del día anterior y la cola pendiente. | A las 8:00 llega un correo con los conteos que coinciden con `datos/bitacora.csv` y la lista de turnos pendientes. | Debería |

## Requisitos no funcionales

| ID | Requisito | Se cumple si... | Prioridad |
|---|---|---|---|
| RNF1 | Disponibilidad: el flujo corre en la nube, sin ninguna computadora del equipo encendida. | En la pestaña *Actions* aparecen ejecuciones con evento `schedule` cada hora durante al menos 24 h seguidas, sin fallas, mientras las computadoras del equipo estaban apagadas (captura de la lista de runs). La latencia de cada pedido no se mide aquí sino en RF1 y RF6. | Debe |
| RNF2 | Robustez: un correo con datos malos o un archivo dañado no detiene el proceso de los demás. | Al mandar juntos P9, P10 y P1, P1 se cotiza bien y P9 y P10 reciben su error. | Debe |
| RNF3 | Mantenibilidad y seguridad: precios, acabados y vigencia se cambian en `datos/*.csv`, no en el código; la cuenta de Gmail y su contraseña de aplicación viven en GitHub Secrets, nunca en el repositorio. | Se agrega el acabado «Laminado» en `datos/precios.csv` y el siguiente pedido con ese acabado se cotiza; buscar «contrasena» o «@gmail» en `flujo/` no encuentra ningún valor real; los cuatro Secrets existen en *Settings > Secrets and variables > Actions*. | Debe |
| RNF4 | Privacidad: el repositorio público solo contiene datos simulados. El flujo usa un buzón exclusivo de pruebas, solo atiende a los remitentes del conjunto de pruebas y no guarda remitentes ni Message-ID reales. | Tras una semana de flujo, `datos/bitacora.csv` no contiene ningún «@» ni nombre de remitente; un correo de una cuenta fuera de `REMITENTES_PRUEBA` queda IGNORADO sin respuesta (prueba automática `test_rnf4_*`). | Debe |

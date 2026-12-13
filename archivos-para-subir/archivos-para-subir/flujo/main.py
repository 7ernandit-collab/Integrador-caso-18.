"""Punto de entrada del flujo. Lo ejecuta GitHub Actions, nadie lo corre a mano:

    python flujo/main.py revisar   cada 5 minutos: cotiza pedidos nuevos y atiende confirmaciones
    python flujo/main.py reporte   cada día a las 8:00: resumen para el responsable

Variables de entorno (GitHub Secrets): GMAIL_USUARIO, GMAIL_CONTRASENA_APP, CORREO_OPERADOR
y REMITENTES_PRUEBA (correos del conjunto de pruebas; si está vacía se atiende a todos).
"""
import os
import re
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import datos
from correo import Gmail, huella
from cotizacion import buscar_acabado, calcular_cotizacion, formato_moneda, leer_copias
from pdf_utils import contar_paginas, generar_pdf_cotizacion
from rangos import asignar_paginas, compactar_rangos, leer_instrucciones
from textos import (aviso_operador, cuerpo_cotizacion, cuerpo_error, interpretar_respuesta,
                    separar_remitente, texto_nuevo)

ZONA = ZoneInfo("America/Mexico_City")
MAX_MENSAJES_POR_VUELTA = 20
AUTOMATICOS = re.compile(r"mailer-daemon|postmaster|no-?reply", re.IGNORECASE)


def ahora():
    return datetime.now(ZONA)


def revisar_correo(gmail, operador):
    config = datos.leer_config()
    desde = datetime.fromisoformat(config["procesar_desde"])
    reintentar_avisos(gmail, operador)  # avisos al operador que fallaron en una vuelta anterior
    mensajes = gmail.mensajes_recientes(dias=7, excluir_ids=datos.ids_procesados(),
                                        maximo=MAX_MENSAJES_POR_VUELTA)
    for mensaje in sorted(mensajes, key=lambda m: m.fecha):
        momento = ahora().isoformat(timespec="minutes")
        remitente = separar_remitente(mensaje.de)[1]
        if mensaje.fecha < desde or remitente == gmail.usuario.lower():
            datos.registrar_bitacora(momento, mensaje, "IGNORADO",
                                     "Anterior a procesar_desde o enviado por la imprenta")
            continue
        if not datos.remitente_permitido(remitente):
            # Privacidad: correo ajeno al conjunto de pruebas. Solo se guarda la huella del id
            # para no volver a leerlo; no se guarda ni se reenvía nada más.
            datos.registrar_bitacora(momento, mensaje, "IGNORADO", "Remitente fuera del conjunto de pruebas")
            continue
        try:
            atender_mensaje(gmail, mensaje, config, operador)
        except Exception as e:  # un correo que falla no detiene a los demás (RNF2)
            datos.registrar_bitacora(momento, mensaje, "FALLA", type(e).__name__)
            try:  # si el aviso también falla (p. ej. SMTP caído), seguimos con el siguiente correo
                gmail.enviar(operador, "Imprenta: falla al procesar un correo",
                             f"De: {mensaje.de}\nAsunto: {mensaje.asunto}\nError: {e!r}\n\nRevisa ese correo a mano.")
            except Exception:
                pass


def atender_mensaje(gmail, mensaje, config, operador):
    """Decide si el correo es un pedido nuevo o la respuesta a una cotización."""
    if AUTOMATICOS.search(mensaje.de):
        datos.registrar_bitacora(ahora().isoformat(timespec="minutes"), mensaje, "IGNORADO", "Correo automático")
        return
    texto = texto_nuevo(mensaje.texto)
    pdfs = [a for a in mensaje.adjuntos if a[2] == "application/pdf" or a[0].lower().endswith(".pdf")]
    folio = re.search(config["prefijo_folio"] + r"-\d{4}", mensaje.asunto + "\n" + texto, re.IGNORECASE)
    previo = datos.buscar_pedido(folio.group(0) if folio else None, mensaje.relacionados)

    if previo and not pdfs:
        atender_respuesta(gmail, mensaje, texto, previo, config, operador)
    else:
        atender_pedido_nuevo(gmail, mensaje, texto, pdfs, config)


def responder(gmail, mensaje, cuerpo, asunto=None, adjuntos=()):
    asunto = asunto or (mensaje.asunto if mensaje.asunto.lower().startswith("re:") else f"Re: {mensaje.asunto}")
    return gmail.enviar(mensaje.de, asunto, cuerpo, adjuntos, responde_a=mensaje)


def atender_pedido_nuevo(gmail, mensaje, texto, pdfs, config):
    """Pasos 3 a 11 del flujo: leer, validar, calcular, generar PDF y responder."""
    nombre_correo, correo_cliente = separar_remitente(mensaje.de)
    instrucciones = leer_instrucciones(texto)
    cliente = instrucciones["nombre"] or nombre_correo
    errores = []

    paginas = 0
    if not pdfs:
        errores.append("No encontramos un archivo PDF adjunto.")
    elif len(pdfs) > 1:
        errores.append(f"Recibimos {len(pdfs)} PDF; envía un solo PDF por correo.")
    else:
        paginas = contar_paginas(pdfs[0][1])
        if paginas == 0:
            errores.append(f"No pudimos abrir «{pdfs[0][0]}»: parece dañado o no es un PDF.")

    asignacion = None
    if paginas:
        asignacion = asignar_paginas(instrucciones, paginas)
        errores += asignacion["errores"]
    precios = datos.leer_precios()
    acabado, error_acabado = buscar_acabado(instrucciones["acabado"], precios)
    copias, error_copias = leer_copias(instrucciones["copias"])
    errores += [e for e in (error_acabado, error_copias) if e]

    momento = ahora()
    if errores:
        responder(gmail, mensaje, cuerpo_error(cliente, errores, config["nombre_negocio"]))
        datos.registrar_bitacora(momento.isoformat(timespec="minutes"), mensaje, "ERROR", " | ".join(errores))
        return

    cotizacion = calcular_cotizacion(asignacion, acabado, copias, precios)
    folio = datos.siguiente_folio(config["prefijo_folio"])
    datos.guardar_pdf_cliente(folio, pdfs[0][1])
    sin_indicar = asignacion["sin_indicar"]
    pedido = {
        "folio": folio,
        "fecha": momento.isoformat(timespec="minutes"),
        "vence": (momento + timedelta(days=int(config["vigencia_dias"]))).isoformat(timespec="minutes"),
        "cliente": cliente,
        "correo": correo_cliente,
        "archivo": pdfs[0][0],
        "paginas": paginas,
        "paginas_color": len(asignacion["color"]),
        "rangos_color": compactar_rangos(asignacion["color"]),
        "paginas_bn": len(asignacion["bn"]),
        "rangos_bn": compactar_rangos(asignacion["bn"]),
        "acabado": acabado["nombre"],
        "copias": copias,
        "total": cotizacion["total"],
        "estado": datos.COTIZADO,
        "id_mensaje": huella(mensaje.id),
        "notas": (f"No indicaste las páginas {compactar_rangos(sin_indicar)}; se cotizaron en blanco y negro."
                  if sin_indicar else ""),
    }
    pdf = generar_pdf_cotizacion(pedido, cotizacion, config["nombre_negocio"])
    pedido["id_cotizacion"] = huella(responder(
        gmail, mensaje, cuerpo_cotizacion(pedido, cotizacion, config["nombre_negocio"]),
        asunto=f"Cotización {folio} - {mensaje.asunto}",
        adjuntos=[(f"Cotizacion-{folio}.pdf", pdf, "application/pdf")]))
    datos.agregar("pedidos", pedido)
    datos.registrar_bitacora(pedido["fecha"], mensaje, "COTIZADO", f"{folio} {formato_moneda(cotizacion['total'])}")


def atender_respuesta(gmail, mensaje, texto, pedido, config, operador):
    """Pasos 12 a 15: el cliente responde a la cotización."""
    intencion = interpretar_respuesta(texto)
    momento = ahora().isoformat(timespec="minutes")
    folio, estado = pedido["folio"], pedido["estado"]
    firma = "\n\n" + config["nombre_negocio"]

    def contestar(cuerpo):
        responder(gmail, mensaje, cuerpo + firma)

    # Autorización: solo el correo que pidió la cotización puede confirmarla o cancelarla.
    if separar_remitente(mensaje.de)[1] != pedido["correo"].strip().lower():
        datos.registrar_bitacora(momento, mensaje, "RECHAZADO",
                                 f"{folio}: el remitente no es el cliente del pedido")
        return

    if intencion == "OTRO":
        datos.registrar_bitacora(momento, mensaje, "RESPUESTA", f"{folio}: sin confirmar ni cancelar")
        if estado == datos.COTIZADO:
            contestar(f"Para mandar a imprimir el pedido {folio} responde con la palabra CONFIRMO. "
                      "Para cancelarlo responde CANCELAR.")
        return
    if estado == datos.CONFIRMADO:
        datos.registrar_bitacora(momento, mensaje, "RESPUESTA", f"{folio}: ya estaba confirmado")
        contestar(f"Tu pedido {folio} ya está en la cola de impresión. Te avisamos cuando esté listo.")
        return
    if estado != datos.COTIZADO:
        datos.registrar_bitacora(momento, mensaje, "RESPUESTA", f"{folio}: estado {estado}")
        contestar(f"El pedido {folio} está {estado.lower()}. Si lo quieres imprimir, envía de nuevo el PDF "
                  "con tus indicaciones.")
        return
    if intencion == "CANCELA":
        datos.cambiar_estado(folio, datos.CANCELADO)
        datos.registrar_bitacora(momento, mensaje, "CANCELADO", folio)
        contestar(f"Cancelamos el pedido {folio}. Gracias.")
        return
    if ahora() > datetime.fromisoformat(pedido["vence"]):
        datos.cambiar_estado(folio, datos.VENCIDO)
        datos.registrar_bitacora(momento, mensaje, "VENCIDO", folio)
        contestar(f"La cotización {folio} venció el {pedido['vence'][:10]}. Envía de nuevo el PDF y te "
                  "mandamos una cotización con precios actuales.")
        return

    # Confirmado: pasa a la cola de impresión (RF7). Primero se guarda el estado y la cola
    # (aviso PENDIENTE); si el aviso al operador falla, queda REINTENTAR y se manda en la
    # siguiente vuelta (reintentar_avisos), así nunca se pierde un trabajo confirmado.
    datos.cambiar_estado(folio, datos.CONFIRMADO)
    turno = datos.agregar_a_cola(pedido, momento)
    enviado = avisar_operador(gmail, operador, pedido, turno)
    contestar(f"¡Listo! Tu pedido {folio} pasó a la cola de impresión con el turno {turno}. "
              f"Total a pagar: {formato_moneda(float(pedido['total']))}.")
    datos.registrar_bitacora(momento, mensaje, "CONFIRMADO",
                             f"{folio} turno {turno}" + ("" if enviado else " (aviso al operador por reintentar)"))


def avisar_operador(gmail, operador, pedido, turno):
    """Manda al operador el aviso con el PDF del cliente y lo anota en la cola. True si salió."""
    folio = pedido["folio"]
    try:
        pdf_cliente = (datos.ARCHIVOS / f"{folio}.pdf").read_bytes()
        gmail.enviar(operador, f"Cola de impresión: turno {turno} ({folio})", aviso_operador(pedido, turno),
                     [(f"Turno-{int(turno):03d}_{folio}_{pedido['archivo']}", pdf_cliente, "application/pdf")])
    except Exception:
        datos.marcar_aviso(turno, "REINTENTAR")
        return False
    datos.marcar_aviso(turno, "ENVIADO")
    return True


def reintentar_avisos(gmail, operador):
    for fila in datos.avisos_pendientes():
        pedido = datos.buscar_pedido(fila["folio"])
        if pedido:
            avisar_operador(gmail, operador, pedido, int(fila["turno"]))


def reporte_diario(gmail, operador):
    """Resumen de las últimas 24 horas para el responsable (RF8)."""
    hace_24h = ahora() - timedelta(hours=24)
    recientes = [f for f in datos.leer("bitacora") if datetime.fromisoformat(f["fecha"]) >= hace_24h]
    contar = lambda tipo: sum(1 for f in recientes if f["tipo"] == tipo)  # noqa: E731
    cola = [f for f in datos.leer("cola") if f["estado"] == "PENDIENTE"]
    lineas = [
        "Resumen de las últimas 24 horas",
        "",
        f"Cotizaciones enviadas: {contar('COTIZADO')}",
        f"Pedidos confirmados: {contar('CONFIRMADO')}",
        f"Pedidos cancelados: {contar('CANCELADO')}",
        f"Correos con datos incompletos (se pidió corrección al cliente): {contar('ERROR')}",
        f"Fallas que hay que revisar a mano: {contar('FALLA')}",
        "",
        f"Cola de impresión pendiente: {len(cola)} trabajos",
        f"Avisos al operador por reintentar: {len(datos.avisos_pendientes())}",
    ] + [f"  Turno {f['turno']} | {f['folio']} | {f['cliente']} | color {f['rangos_color']} | "
         f"B/N {f['rangos_bn']} | {f['acabado']} | {f['copias']} copias" for f in cola]
    gmail.enviar(operador, "Imprenta: reporte diario", "\n".join(lineas))


if __name__ == "__main__":
    gmail = Gmail(os.environ["GMAIL_USUARIO"], os.environ["GMAIL_CONTRASENA_APP"])
    operador = os.environ.get("CORREO_OPERADOR") or gmail.usuario
    accion = sys.argv[1] if len(sys.argv) > 1 else "revisar"
    if accion == "reporte":
        reporte_diario(gmail, operador)
    else:
        revisar_correo(gmail, operador)

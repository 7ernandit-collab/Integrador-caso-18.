"""Conexión con Gmail: leer el buzón por IMAP y enviar por SMTP.

El usuario y la contraseña de aplicación de Gmail llegan por variables de
entorno, que GitHub Actions toma de los Secrets del repositorio.
"""
import email
import email.header
import email.policy
import hashlib
import imaplib
import re
import smtplib
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from email.message import EmailMessage
from email.utils import parsedate_to_datetime, make_msgid


def huella(id_mensaje):
    """Huella irreversible (SHA-256, 16 caracteres) de un Message-ID.

    En datos/ se guarda la huella y nunca el identificador real del correo,
    así el repositorio público no expone ids de mensajes (corrección de privacidad).
    """
    return hashlib.sha256(str(id_mensaje or "").strip().encode("utf-8")).hexdigest()[:16]


@dataclass
class Mensaje:
    id: str                      # Message-ID del correo
    de: str                      # «Ana López <ana@correo.com>»
    asunto: str
    fecha: datetime
    texto: str                   # cuerpo en texto plano
    adjuntos: list = field(default_factory=list)       # [(nombre, bytes, tipo)]
    relacionados: list = field(default_factory=list)   # ids de In-Reply-To y References


def _decodificar(valor):
    return str(email.header.make_header(email.header.decode_header(valor or "")))


def _texto_plano(msg):
    """Cuerpo en texto plano (Gmail, Outlook y los celulares siempre mandan esta versión)."""
    parte = msg.get_body(preferencelist=("plain",))
    return parte.get_content() if parte is not None else ""


def convertir(crudo):
    """Bytes de un correo (RFC 822) -> Mensaje."""
    msg = email.message_from_bytes(crudo, policy=email.policy.default)
    adjuntos = [(_decodificar(p.get_filename()), p.get_payload(decode=True) or b"", p.get_content_type())
                for p in msg.iter_attachments() if p.get_filename()]
    relacionados = re.findall(r"<[^>]+>", (msg.get("In-Reply-To") or "") + " " + (msg.get("References") or ""))
    try:
        fecha = parsedate_to_datetime(msg["Date"])
    except (TypeError, ValueError):
        fecha = datetime.now().astimezone()
    return Mensaje(id=(msg.get("Message-ID") or make_msgid()).strip(), de=_decodificar(msg["From"]),
                   asunto=_decodificar(msg["Subject"]), fecha=fecha, texto=_texto_plano(msg),
                   adjuntos=adjuntos, relacionados=relacionados)


class Gmail:
    def __init__(self, usuario, contrasena):
        self.usuario = usuario
        self.contrasena = contrasena

    def mensajes_recientes(self, dias, excluir_ids, maximo):
        """Correos de la bandeja de entrada de los últimos `dias`, sin los ya procesados.

        `excluir_ids` son huellas (ver `huella`), no los Message-ID reales.
        """
        imap = imaplib.IMAP4_SSL("imap.gmail.com")
        try:
            imap.login(self.usuario, self.contrasena)
            imap.select("INBOX", readonly=True)
            desde = (datetime.now() - timedelta(days=dias)).strftime("%d-%b-%Y")
            _, datos = imap.search(None, "SINCE", desde)
            mensajes = []
            for num in datos[0].split():
                _, cab = imap.fetch(num, "(BODY.PEEK[HEADER.FIELDS (MESSAGE-ID)])")
                id_msg = email.message_from_bytes(cab[0][1]).get("Message-ID", "").strip()
                if huella(id_msg) in excluir_ids:
                    continue
                _, completo = imap.fetch(num, "(BODY.PEEK[])")
                mensajes.append(convertir(completo[0][1]))
                if len(mensajes) >= maximo:
                    break
            return mensajes
        finally:
            imap.logout()

    def enviar(self, para, asunto, cuerpo, adjuntos=(), responde_a=None):
        """Envía un correo de texto plano. Si responde_a es un Mensaje, queda en el mismo hilo.

        Devuelve el Message-ID del correo enviado.
        """
        msg = EmailMessage()
        msg["From"] = self.usuario
        msg["To"] = para
        msg["Subject"] = asunto
        msg["Message-ID"] = make_msgid(domain="imprenta.local")
        if responde_a is not None:
            msg["In-Reply-To"] = responde_a.id
            msg["References"] = " ".join(responde_a.relacionados + [responde_a.id])
        msg.set_content(cuerpo)
        for nombre, contenido, tipo in adjuntos:
            principal, secundario = tipo.split("/")
            msg.add_attachment(contenido, maintype=principal, subtype=secundario, filename=nombre)
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(self.usuario, self.contrasena)
            smtp.send_message(msg)
        return msg["Message-ID"]

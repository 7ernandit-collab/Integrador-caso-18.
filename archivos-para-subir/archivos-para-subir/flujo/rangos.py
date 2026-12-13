"""Lee las indicaciones del cliente y reparte las páginas entre color y B/N.

Es la RESTRICCIÓN del caso 18 (RF3) y parte de la validación (RF4).
No usa correo ni archivos: se prueba con texto suelto (pruebas/test_logica.py).
"""
import re
import unicodedata


def normalizar(texto):
    """Quita acentos, pasa a minúsculas y recorta espacios."""
    texto = unicodedata.normalize("NFD", str(texto or ""))
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return texto.lower().strip()


# Palabras clave que el cliente puede escribir antes de los dos puntos.
CLAVES = {
    "color": r"(?:p[aá]ginas?\s+(?:a|en)\s+)?colou?r(?:es)?",
    "bn": r"(?:p[aá]ginas?\s+(?:a|en)\s+)?(?:blanco\s*(?:y|e)\s*negro|b\s*/\s*n|b\s*y\s*n|byn|bn|escala\s+de\s+grises|grises)",
    "acabado": r"acabados?",
    "copias": r"(?:n[uú]mero\s+de\s+)?(?:copias|juegos|tantos)",
    "nombre": r"nombre",
}


def leer_instrucciones(cuerpo):
    """Busca las líneas «Color:», «Blanco y negro:», «Acabado:», «Copias:» y «Nombre:».

    Lo que no aparezca queda en None.
    """
    # Si todo viene en una línea («Color: 1-3; B/N: 4-9») se parte antes de cada clave.
    claves_en_linea = "|".join(CLAVES[c] for c in ("color", "bn", "acabado", "copias"))
    separado = re.sub(r"[;,.]?[ \t]*(?=(?:" + claves_en_linea + r")\s*:)", "\n",
                      str(cuerpo or ""), flags=re.IGNORECASE)

    resultado = {campo: None for campo in CLAVES}
    for linea in separado.splitlines():
        for campo, clave in CLAVES.items():
            m = re.match(r"^\s*[-*•]?\s*" + clave + r"\s*[:=]\s*(.*)$", linea, re.IGNORECASE)
            if m and resultado[campo] is None:
                resultado[campo] = m.group(1).strip()
    return resultado


def parsear_rangos(texto, total_paginas):
    """Convierte «1-3, 8 y 10 a 12» en la lista de páginas.

    Acepta también «todas», «ninguna» y «el resto».
    Devuelve {"paginas": [...], "resto": bool, "errores": [...]}.
    """
    t = normalizar(texto).rstrip(".")
    salida = {"paginas": [], "resto": False, "errores": []}

    if re.fullmatch(r"(ninguna|ninguno|ningunas|no|0|-)?", t):
        return salida
    if re.fullmatch(r"todas?|todo|todo el documento|todas las paginas", t):
        salida["paginas"] = list(range(1, total_paginas + 1))
        return salida
    if re.fullmatch(r"el resto|resto|las demas|demas|las otras|las restantes|restantes", t):
        salida["resto"] = True
        return salida

    t = re.sub(r"\bp(?:aginas?|ags?|g)\b\.?", " ", t)            # «págs. 3-5»
    t = t.replace("–", "-").replace("—", "-")          # guiones largos
    t = re.sub(r"(\d)\s*(?:a|al|hasta)\s*(\d|fin|final|ultima)", r"\1-\2", t)  # «1 a 3»
    t = re.sub(r"\s+y\s+", ",", t)
    t = re.sub(r"\s*-\s*", "-", t)

    paginas = set()
    invalidas = []
    for pieza in filter(None, re.split(r"[\s,;]+", t)):
        m = re.fullmatch(r"(\d+)(?:-(\d+|fin|final|ultima))?", pieza)
        if not m:
            invalidas.append(pieza)
            continue
        inicio = int(m.group(1))
        if m.group(2) is None:
            fin = inicio
        elif m.group(2).isdigit():
            fin = int(m.group(2))
        else:
            fin = total_paginas
        if inicio > fin:
            salida["errores"].append(f"El rango {pieza} está al revés; escríbelo de menor a mayor.")
        elif inicio < 1 or fin > total_paginas:
            salida["errores"].append(f"El rango {pieza} no existe: el PDF tiene {total_paginas} páginas.")
        else:
            paginas.update(range(inicio, fin + 1))

    if invalidas:
        salida["errores"].insert(0, f"«{str(texto).strip()}» no son páginas ni rangos válidos (ejemplo: 1-3, 8).")
    salida["paginas"] = sorted(paginas)
    return salida


def asignar_paginas(instrucciones, total_paginas):
    """Reparte todas las páginas del PDF entre color y blanco y negro.

    - Si el cliente solo indica un tipo, el resto va al otro.
    - Si una página aparece en los dos, es error (no se adivina).
    - Si indica los dos y faltan páginas, esas se cotizan en B/N y se avisa.
    """
    r = {"color": [], "bn": [], "sin_indicar": [], "errores": []}
    if instrucciones["color"] is None and instrucciones["bn"] is None:
        r["errores"].append("No indicaste qué páginas van a color y cuáles en blanco y negro.")
        return r

    resto = {"paginas": [], "resto": True, "errores": []}
    color = resto if instrucciones["color"] is None else parsear_rangos(instrucciones["color"], total_paginas)
    bn = resto if instrucciones["bn"] is None else parsear_rangos(instrucciones["bn"], total_paginas)
    r["errores"] = color["errores"] + bn["errores"]
    if color["resto"] and bn["resto"]:
        r["errores"].append("Color y blanco y negro no pueden ser los dos «el resto».")
    if r["errores"]:
        return r

    todas = range(1, total_paginas + 1)
    en_color, en_bn = set(color["paginas"]), set(bn["paginas"])
    repetidas = sorted(en_color & en_bn)
    if repetidas:
        r["errores"].append("Estas páginas aparecen en color y también en blanco y negro: "
                            f"{compactar_rangos(repetidas)}.")
        return r

    if color["resto"]:
        r["bn"] = sorted(en_bn)
        r["color"] = [p for p in todas if p not in en_bn]
    elif bn["resto"]:
        r["color"] = sorted(en_color)
        r["bn"] = [p for p in todas if p not in en_color]
    else:
        r["color"] = sorted(en_color)
        r["sin_indicar"] = [p for p in todas if p not in en_color and p not in en_bn]
        r["bn"] = sorted(en_bn | set(r["sin_indicar"]))
    return r


def compactar_rangos(paginas):
    """[1, 2, 3, 8, 10, 11] -> "1-3, 8, 10-11". Lista vacía -> "ninguna"."""
    if not paginas:
        return "ninguna"
    partes = []
    inicio = anterior = paginas[0]
    for p in list(paginas[1:]) + [None]:
        if p is not None and p == anterior + 1:
            anterior = p
            continue
        partes.append(str(inicio) if inicio == anterior else f"{inicio}-{anterior}")
        inicio = anterior = p
    return ", ".join(partes)

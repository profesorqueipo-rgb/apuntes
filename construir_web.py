#!/usr/bin/env python3
"""Reconstruye la web de GitHub Pages con todos los apuntes.

Uso:  python3 construir_web.py
Copia los HTML y PDF de cada asignatura (Apuntes/<nivel>/...) a esta carpeta,
todos en la raíz y sin subcarpetas, con nombres limpios, les añade la cabecera HTML que necesita un navegador y un
enlace de vuelta a la portada, y genera index.html (la portada).
Vuelve a ejecutarlo cada vez que añadas o cambies apuntes.
"""
import html
import re
import unicodedata
import shutil
from pathlib import Path

WEB = Path(__file__).resolve().parent
SRC = WEB.parent  # carpeta Apuntes

CURSO = "2026-27"

ASIGNATURAS = [
    {
        "id": "eso1",
        "corto": "Mat. · 1º ESO",
        "carpeta": "1eso-matematicas",
        "origen": "1º ESO Matemáticas",
        "nivel": "1º ESO",
        "nombre": "Matemáticas",
        "color": "ink",
        "completo": {
            "html": "Apuntes/apuntes-1eso-curso-completo.html",
            "pdf_sin": "Apuntes/Apuntes 1ESO Mat - curso completo (sin soluciones).pdf",
            "pdf_con": "Apuntes/Apuntes 1ESO Mat - curso completo (con soluciones).pdf",
        },
        "partes": [
            {"titulo": "UP1 · Los ladrillos para construir los números", "slug": "up1", "html": "Apuntes/apuntes-1eso-up1.html",
             "pdf_sin": "Apuntes/Apuntes 1ESO Mat - UP1 Los ladrillos para construir los números (sin soluciones).pdf",
             "pdf_con": "Apuntes/Apuntes 1ESO Mat - UP1 Los ladrillos para construir los números (con soluciones).pdf",
             "temas": [("t1", "Potencias y raíces"), ("t2", "Divisibilidad")]},
            {"titulo": "UP2 · Situaciones proporcionales", "slug": "up2", "html": "Apuntes/apuntes-1eso-up2.html",
             "pdf_sin": "Apuntes/Apuntes 1ESO Mat - UP2 Situaciones proporcionales (sin soluciones).pdf",
             "pdf_con": "Apuntes/Apuntes 1ESO Mat - UP2 Situaciones proporcionales (con soluciones).pdf",
             "temas": [("t3", "Estadística"), ("t4", "Fracciones y decimales"), ("t5", "Proporcionalidad y porcentajes")]},
            {"titulo": "UP3 · Álgebra y enteros", "slug": "up3", "html": "Apuntes/apuntes-1eso-up3.html",
             "pdf_sin": "Apuntes/Apuntes 1ESO Mat - UP3 Álgebra y enteros (sin soluciones).pdf",
             "pdf_con": "Apuntes/Apuntes 1ESO Mat - UP3 Álgebra y enteros (con soluciones).pdf",
             "temas": [("t6", "Números enteros"), ("t7", "Álgebra"), ("t8", "Funciones")]},
            {"titulo": "UP4 · Geometría", "slug": "up4", "html": "Apuntes/apuntes-1eso-up4.html",
             "pdf_sin": "Apuntes/Apuntes 1ESO Mat - UP4 Geometría (sin soluciones).pdf",
             "pdf_con": "Apuntes/Apuntes 1ESO Mat - UP4 Geometría (con soluciones).pdf",
             "temas": [("t9", "Rectas y ángulos"), ("t10", "Figuras planas"), ("t11", "Perímetros y áreas")]},
        ],
        "extras": [
            {"titulo": "Colección de ejercicios por tema", "slug": "coleccion",
             "html": "Colección de ejercicios/coleccion-ejercicios-1eso.html",
             "pdf_sin": "Colección de ejercicios/Colección ejercicios 1ESO Mat (sin soluciones).pdf",
             "pdf_con": "Colección de ejercicios/Colección ejercicios 1ESO Mat (con soluciones).pdf"},
        ] + [
            {"titulo": f"Cuadernillo UP{k}", "slug": f"cuadernillo-up{k}",
             "html": f"Cuadernillos/cuadernillo-UP{k}-1eso.html",
             "pdf_sin": f"Cuadernillos/Cuadernillo UP{k} 1ESO Mat (sin soluciones).pdf",
             "pdf_con": f"Cuadernillos/Cuadernillo UP{k} 1ESO Mat (con soluciones).pdf"} for k in range(1, 5)
        ],
    },
    {
        "id": "eso4",
        "corto": "Mat. B · 4º ESO",
        "carpeta": "4eso-matematicas-b",
        "origen": "4º ESO Matemáticas B",
        "nivel": "4º ESO",
        "nombre": "Matemáticas B",
        "color": "violet",
        "completo": {
            "html": "Apuntes/apuntes-4eso-matB-curso-completo.html",
            "pdf_sin": "Apuntes/Apuntes 4ESO MatB - curso completo (sin soluciones).pdf",
            "pdf_con": "Apuntes/Apuntes 4ESO MatB - curso completo (con soluciones).pdf",
        },
        "partes": [
            {"titulo": "1ª evaluación", "slug": "1eval", "html": "Apuntes/apuntes-4eso-matB-1eval.html",
             "temas": [("t11", "La realidad en números"), ("t31", "Un lenguaje universal"),
                       ("t32", "La igualdad es la clave"), ("t33", "No me da igual")]},
            {"titulo": "2ª evaluación", "slug": "2eval", "html": "Apuntes/apuntes-4eso-matB-2eval.html",
             "temas": [("t21a", "Semejanza"), ("t21b", "Trigonometría"),
                       ("t21c", "Resolución de triángulos"), ("t22", "Orientando el plano")]},
            {"titulo": "3ª evaluación", "slug": "3eval", "html": "Apuntes/apuntes-4eso-matB-3eval.html",
             "temas": [("t34a", "Características de las funciones"), ("t34b", "Funciones elementales"),
                       ("t41", "Correlaciones"), ("t42", "Las leyes del azar")]},
        ],
        "extras": [
            {"titulo": "Colección de ejercicios por tema", "slug": "coleccion",
             "html": "Colección de ejercicios/coleccion-ejercicios-4eso-matB.html",
             "pdf_sin": "Colección de ejercicios/Colección ejercicios 4ESO MatB (sin soluciones).pdf",
             "pdf_con": "Colección de ejercicios/Colección ejercicios 4ESO MatB (con soluciones).pdf"},
            {"titulo": "Cuadernillo UP1", "slug": "cuadernillo-up1",
             "html": "Cuadernillos/cuadernillo-UP1-4eso-matB.html",
             "pdf_sin": "Cuadernillos/Cuadernillo UP1 4ESO MatB (sin soluciones).pdf",
             "pdf_con": "Cuadernillos/Cuadernillo UP1 4ESO MatB (con soluciones).pdf"},
            {"titulo": "Cuadernillo UP2 (hasta sistemas)", "slug": "cuadernillo-up2",
             "html": "Cuadernillos/cuadernillo-UP2-4eso-matB.html",
             "pdf_sin": "Cuadernillos/Cuadernillo UP2 4ESO MatB (sin soluciones).pdf",
             "pdf_con": "Cuadernillos/Cuadernillo UP2 4ESO MatB (con soluciones).pdf"},
        ],
    },
    {
        "id": "mat1",
        "corto": "Mat. I · 1º Bach",
        "carpeta": "1bach-matematicas-i",
        "origen": "1º Bachillerato Matemáticas I",
        "nivel": "1º Bachillerato",
        "nombre": "Matemáticas I",
        "color": "teal",
        "completo": {
            "html": "Apuntes/apuntes-1bach-matI-curso-completo.html",
            "pdf_sin": "Apuntes/Apuntes 1Bach Mat I - curso completo (sin soluciones).pdf",
            "pdf_con": "Apuntes/Apuntes 1Bach Mat I - curso completo (con soluciones).pdf",
        },
        "partes": [
            {"titulo": f"UP{k} · {u}", "slug": f"up{k}", "html": f"Apuntes/apuntes-1bach-matI-up{k}.html",
             "pdf_sin": f"Apuntes/Apuntes 1Bach Mat I - UP{k} {u} (sin soluciones).pdf",
             "pdf_con": f"Apuntes/Apuntes 1Bach Mat I - UP{k} {u} (con soluciones).pdf",
             "temas": temas}
            for k, u, temas in [
                (1, "Álgebra y trigonometría", [("t1", "Números reales"), ("t2", "Álgebra"), ("t3", "Trigonometría")]),
                (2, "Geometría", [("t4", "Números complejos"), ("t5", "Geometría analítica"), ("cn", "Anexo: cónicas")]),
                (3, "Funciones", [("t6", "Funciones"), ("t7", "Sucesiones"), ("t8", "Límites y continuidad"),
                                  ("t9", "Derivadas"), ("t10", "Aplicaciones de las derivadas")]),
                (4, "Estadística y probabilidad", [("t11", "Estadística bidimensional"), ("t12", "Probabilidad")]),
            ]
        ],
        "extras": [],
    },
    {
        "id": "mat2",
        "corto": "Mat. II · 2º Bach",
        "carpeta": "2bach-matematicas-ii",
        "origen": "2º Bachillerato Matemáticas II",
        "nivel": "2º Bachillerato",
        "nombre": "Matemáticas II",
        "color": "red",
        "completo": {
            "html": "Apuntes/apuntes-2bach-matII-curso-completo.html",
            "pdf_sin": "Apuntes/Apuntes 2Bach Mat II - curso completo (sin soluciones).pdf",
            "pdf_con": "Apuntes/Apuntes 2Bach Mat II - curso completo (con soluciones).pdf",
        },
        "partes": [
            {"titulo": "UP1 · Números y álgebra", "slug": "up1", "html": "Apuntes/apuntes-2bach-matII-up1.html",
             "pdf_sin": "Apuntes/Apuntes 2Bach Mat II - UP1 Números y álgebra (sin soluciones).pdf",
             "pdf_con": "Apuntes/Apuntes 2Bach Mat II - UP1 Números y álgebra (con soluciones).pdf",
             "temas": [("t1", "Matrices"), ("t2", "Determinantes"), ("t3", "Sistemas de ecuaciones lineales")]},
            {"titulo": "UP2 · Geometría", "slug": "up2", "html": "Apuntes/apuntes-2bach-matII-up2.html",
             "pdf_sin": "Apuntes/Apuntes 2Bach Mat II - UP2 Geometría (sin soluciones).pdf",
             "pdf_con": "Apuntes/Apuntes 2Bach Mat II - UP2 Geometría (con soluciones).pdf",
             "temas": [("t4", "Vectores en el espacio"), ("t5", "Rectas y planos en el espacio"),
                       ("t6", "Ángulos, distancias, proyecciones y simétricos")]},
            {"titulo": "UP3 · Estadística y probabilidad", "slug": "up3", "html": "Apuntes/apuntes-2bach-matII-up3.html",
             "pdf_sin": "Apuntes/Apuntes 2Bach Mat II - UP3 Estadística y probabilidad (sin soluciones).pdf",
             "pdf_con": "Apuntes/Apuntes 2Bach Mat II - UP3 Estadística y probabilidad (con soluciones).pdf",
             "temas": [("t7", "Probabilidad"), ("t8", "Distribuciones binomial y normal")]},
            {"titulo": "UP4 · Análisis", "slug": "up4", "html": "Apuntes/apuntes-2bach-matII-up4.html",
             "pdf_sin": "Apuntes/Apuntes 2Bach Mat II - UP4 Análisis (sin soluciones).pdf",
             "pdf_con": "Apuntes/Apuntes 2Bach Mat II - UP4 Análisis (con soluciones).pdf",
             "temas": [("t9", "Límites y continuidad"), ("t10", "Derivadas"), ("t11", "Aplicaciones de las derivadas"),
                       ("t12", "Integrales indefinidas"), ("t13", "Integral definida y áreas")]},
        ],
        "extras": [
            {"titulo": "Ejercicios del libro · todas las UP, por temas", "slug": "libro",
             "html": "Apuntes/ejercicios-libro-2bach-matII.html",
             "pdf_sin": "Apuntes/Ejercicios del libro 2Bach Mat II (sin soluciones).pdf",
             "pdf_con": "Apuntes/Ejercicios del libro 2Bach Mat II (con soluciones).pdf"},
        ] + [
            {"titulo": f"Ejercicios del libro · {u}", "slug": f"libro-up{k}",
             "html": f"Ejercicios del libro/ejercicios-libro-2bach-matII-up{k}.html",
             "pdf_sin": f"Ejercicios del libro/Ejercicios del libro 2Bach Mat II - {u} (sin soluciones).pdf",
             "pdf_con": f"Ejercicios del libro/Ejercicios del libro 2Bach Mat II - {u} (con soluciones).pdf"}
            for k, u in enumerate(["UP1 Números y álgebra", "UP2 Geometría", "UP3 Estadística y probabilidad",
                                   "UP4 Análisis"], 1)
        ],
    },
    {
        "id": "ccss2",
        "corto": "CCSS II · 2º Bach",
        "carpeta": "2bach-matematicas-ccss-ii",
        "origen": "2º Bachillerato Matemáticas CCSS II",
        "nivel": "2º Bachillerato",
        "nombre": "Matemáticas Aplicadas a las CCSS II",
        "color": "green",
        "completo": {
            "html": "Apuntes/apuntes-2bach-ccssII-curso-completo.html",
            "pdf_sin": "Apuntes/Apuntes 2Bach CCSS II - curso completo (sin soluciones).pdf",
            "pdf_con": "Apuntes/Apuntes 2Bach CCSS II - curso completo (con soluciones).pdf",
        },
        "partes": [
            {"titulo": "1ª evaluación", "slug": "1eval", "html": "Apuntes/apuntes-2bach-ccssII-1eval.html",
             "pdf_sin": "Apuntes/Apuntes 2Bach CCSS II - 1ª evaluación (sin soluciones).pdf",
             "pdf_con": "Apuntes/Apuntes 2Bach CCSS II - 1ª evaluación (con soluciones).pdf",
             "temas": [("t1", "Matrices"), ("t2", "Determinantes"), ("t3", "Sistemas de ecuaciones lineales"),
                       ("t4", "Programación lineal")]},
            {"titulo": "2ª evaluación", "slug": "2eval", "html": "Apuntes/apuntes-2bach-ccssII-2eval.html",
             "pdf_sin": "Apuntes/Apuntes 2Bach CCSS II - 2ª evaluación (sin soluciones).pdf",
             "pdf_con": "Apuntes/Apuntes 2Bach CCSS II - 2ª evaluación (con soluciones).pdf",
             "temas": [("tc", "Combinatoria"), ("t5", "Probabilidad"), ("t6", "Distribuciones binomial y normal"),
                       ("t7", "Inferencia estadística")]},
            {"titulo": "3ª evaluación", "slug": "3eval", "html": "Apuntes/apuntes-2bach-ccssII-3eval.html",
             "pdf_sin": "Apuntes/Apuntes 2Bach CCSS II - 3ª evaluación (sin soluciones).pdf",
             "pdf_con": "Apuntes/Apuntes 2Bach CCSS II - 3ª evaluación (con soluciones).pdf",
             "temas": [("t8", "Límites y continuidad"), ("t9", "Derivadas y aplicaciones"), ("t10", "Integrales"), ("tp", "Patrones y sucesiones")]},
        ],
        "extras": [],
    },
]

VOLVER_CSS = (
    "<style>.volver-portada{font-family:var(--f-head,cursive);font-weight:700;font-size:16px;"
    "text-decoration:none;color:var(--pencil,#5a5f68);padding:4px 10px 2px;white-space:nowrap}"
    ".volver-portada:hover{text-decoration:underline}"
    ".volver-suelto{display:block;max-width:900px;margin:12px auto 0}</style>"
)
VOLVER_A = '<a class="volver-portada" href="index.html">↩ todos los apuntes</a>'

# avatar del profesor: icono de la pestaña en todas las páginas e icono de app (archivos fijos en esta carpeta:
# favicon-32.png, icon-192.png, icon-512.png, apple-touch-icon.png y manifest.webmanifest; este script no los borra)
ICONOS = ('<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">\n'
          '<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">\n'
          '<link rel="apple-touch-icon" href="apple-touch-icon.png">\n')
ICONOS_PORTADA = (ICONOS + '<meta name="apple-mobile-web-app-title" content="Apuntes">\n'
                  '<link rel="manifest" href="manifest.webmanifest">\n'
                  '<meta name="theme-color" content="#7a46b8">\n')


def con_iconos(s: str) -> str:
    """Añade los iconos del avatar al <head> (o justo tras el charset si no hay <head>)."""
    if 'href="favicon-32.png"' in s:
        return s
    if "</head>" in s:
        return s.replace("</head>", ICONOS + "</head>", 1)
    m = re.search(r'<meta charset="utf-8">\n?', s, re.I)
    return s[:m.end()] + ICONOS + s[m.end():] if m else ICONOS + s


# ---------- licencia ----------
AUTOR = "Guillermo Queipo G."
CC_URL = "https://creativecommons.org/licenses/by-nc-sa/4.0/deed.es"
LIC_CSS = ("<style>.licencia{max-width:900px;margin:22px auto 8px;padding:0 16px;font:13px/1.45 system-ui,-apple-system,sans-serif;"
           "color:var(--pencil,#5a5f68);text-align:center}.licencia a{color:inherit}</style>")
LIC = {
    "propio": (f'<p class="licencia">© {AUTOR} · Apuntes con licencia <a rel="license" href="{CC_URL}">Creative Commons BY-NC-SA 4.0</a>: '
               'puedes compartirlos y adaptarlos citando al autor, sin uso comercial y con la misma licencia. '
               'No cubre los enunciados de la PAU (Universidad de Oviedo) ni los recortes de libros, que conservan sus derechos.</p>'),
    "libro": (f'<p class="licencia">Recopilación: {AUTOR}. Los enunciados y las soluciones son recortes del libro «Unas matemáticas para todos»: '
              'sus derechos son de su autor y no tienen licencia Creative Commons.</p>'),
}
# marca de agua en las páginas propias (como en los PDF: solo el nombre, al 10 %). El texto va en ::before para que
# no se pueda seleccionar ni salga al buscar en la página; pointer-events:none deja pulsar los enlaces de debajo.
MARCA_TXT = "© " + AUTOR
MARCA_WEB = (
    "<style>.marca-agua{position:fixed;inset:0;overflow:hidden;pointer-events:none;z-index:2147483000;"
    "user-select:none;-webkit-user-select:none}"
    ".marca-agua>div{position:absolute;left:-60%;top:-60%;width:220%;height:220%;transform:rotate(-30deg);"
    "display:flex;flex-direction:column;justify-content:space-around}"
    ".marca-agua span{display:block;white-space:nowrap;font-family:var(--f-head,\"Kalam\",cursive);font-weight:700;"
    "font-size:20px;letter-spacing:1.5px;color:#24429c;opacity:.10}"
    ".marca-agua span:nth-child(even){margin-left:-180px}"
    ".marca-agua span::before{content:\"" + (MARCA_TXT + " · ") * 24 + "\"}</style>"
    "<div class=\"marca-agua\" aria-hidden=\"true\"><div>" + "<span></span>" * 24 + "</div></div>"
)

try:  # sello de licencia en los PDF (herramienta local; si no está, los PDF se copian tal cual)
    import sys as _sys
    _sys.path.insert(0, str(Path.home() / "GitHub" / "herramientas-apuntes"))
    import licencia as _lic
except Exception:
    _lic = None


def tipo_de(path) -> str:
    n = Path(path).name.lower()
    return "libro" if ("libro" in n) else "propio"


def preparar_pagina(origen: Path, destino: Path, tipo: str = None):
    """Copia una página de apuntes añadiéndole cabecera HTML, enlace a la portada y pie de licencia."""
    tipo = tipo or tipo_de(destino)
    s = origen.read_text(encoding="utf-8")
    if '<nav class="tabs"' in s:
        s = re.sub(r'(<nav class="tabs".*?)(</nav>)', lambda m: m.group(1) + VOLVER_A + "\n" + m.group(2),
                   s, count=1, flags=re.S)
        extra_top = ""
    else:
        extra_top = VOLVER_A.replace('class="volver-portada"', 'class="volver-portada volver-suelto"')
    pie = LIC_CSS + LIC[tipo]
    if tipo == "propio":
        extra_top = MARCA_WEB + extra_top
    if s.lstrip().lower().startswith("<!doctype"):
        s = s.replace("<body>", "<body>\n" + VOLVER_CSS + extra_top, 1)
        s = s.replace("</body>", pie + "\n</body>", 1) if "</body>" in s else s + pie
    else:
        s = ("<!doctype html>\n<html lang=\"es\">\n<head>\n<meta charset=\"utf-8\">\n"
             "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1,viewport-fit=cover\">\n"
             "</head>\n<body>\n" + VOLVER_CSS + extra_top + "\n" + s + "\n" + pie + "\n</body>\n</html>\n")
    destino.write_text(con_iconos(s), encoding="utf-8")


def copiar_pdf(origen: Path, destino: Path):
    if not origen.exists():
        raise FileNotFoundError(origen)
    if _lic:
        _lic.stamp(str(origen), str(destino), tipo=tipo_de(destino))
        if tipo_de(destino) == "propio" and hasattr(_lic, "marca"):
            _lic.marca(str(destino))   # marca de agua con el nombre (no en los recortes de libros)
    else:
        shutil.copy2(origen, destino)


def e(t):
    return html.escape(t, quote=True)


def preparar_infografia(origen: Path, destino: Path):
    """Las infografías ya traen su marca de agua, su firma y su pie de licencia: solo se les pone el doctype
    y el enlace a la portada (encima de la primera lámina)."""
    s = origen.read_text(encoding="utf-8")
    volver = VOLVER_CSS + VOLVER_A.replace('class="volver-portada"', 'class="volver-portada volver-suelto"') + "\n"
    i = s.find('<nav class="indice-lam')   # el enlace a la portada va encima del índice de láminas
    i = i if i >= 0 else s.find("<section")
    s = s[:i] + volver + s[i:] if i >= 0 else s + volver
    if not s.lstrip().lower().startswith("<!doctype"):
        s = '<!doctype html>\n<html lang="es">\n' + s + "\n</html>\n"
    destino.write_text(con_iconos(s), encoding="utf-8")


def infografias(a, base: Path):
    """Infografías del curso: las oficiales de «Infografías/» si las hay; si no, las de «Infografías/En revisión»
    (publicadas como revision-*, con la etiqueta verde). Devuelve el bloque HTML de la tarjeta del curso."""
    c = a["carpeta"]
    for viejo in list(WEB.glob(f"revision-{c}-infografia-*")) + list(WEB.glob(f"{c}-infografia-*")):
        viejo.unlink()
    oficial = base / "Infografías"
    rev = oficial / "En revisión"
    carpeta, en_rev = (oficial, False) if list(oficial.glob("infografia-*.html")) else (rev, True)
    htmls = sorted(carpeta.glob("infografia-*.html"))
    if not htmls:
        return ""
    # los nombres pueden venir con los acentos descompuestos (NFD) desde OneDrive: se comparan normalizados
    todos = sorted((f for f in carpeta.glob("*.pdf") if unicodedata.normalize("NFC", f.name).startswith("Infografía ")),
                   key=lambda f: unicodedata.normalize("NFC", f.name))
    pdfs = [f for f in todos if not unicodedata.normalize("NFC", f.stem).endswith("curso completo")]
    completo_pdf = next((f for f in todos if unicodedata.normalize("NFC", f.stem).endswith("curso completo")), None)
    piezas = [h for h in htmls if not h.stem.endswith("curso-completo")]
    completo = [h for h in htmls if h.stem.endswith("curso-completo")]
    pref = ("revision-" if en_rev else "") + c + "-infografia-"
    filas = []
    lista = ([(completo[0], completo_pdf, "Todo el curso")] if completo else []) + [
        (h, pdf, unicodedata.normalize("NFC", pdf.stem).split(" - ", 1)[1] if pdf else h.stem) for h, pdf in zip(piezas, pdfs + [None] * len(piezas))]
    for h, pdf, titulo in lista:
        slug = "curso-completo" if h.stem.endswith("curso-completo") else h.stem.rsplit("-", 1)[1]
        preparar_infografia(h, WEB / f"{pref}{slug}.html")
        chips = f'<a class="chip" href="{pref}{slug}.html">web</a>'
        if pdf:
            copiar_pdf(pdf, WEB / f"{pref}{slug}.pdf")
            chips += f'<a class="chip pdf" href="{pref}{slug}.pdf">PDF</a>'
        filas.append(f'<li><a class="extra-tit" href="{pref}{slug}.html">{e(titulo)}</a><span class="chips">{chips}</span></li>')
    etq = ' <span class="etq-rev">en revisión</span>' if en_rev else ""
    return (f'<h3 class="v">Infografías: un tema en una lámina{etq}</h3>'
            f'<ul class="extras infografias">{"".join(filas)}</ul>')


def construir():
    fuentes = None
    tarjetas, pestanas = [], []
    for a in ASIGNATURAS:
        base = SRC / a["origen"]
        # todo va en la raíz (sin carpetas), con el nombre de la asignatura delante
        if (WEB / a["carpeta"]).is_dir():
            shutil.rmtree(WEB / a["carpeta"])
        for viejo in WEB.glob(a["carpeta"] + "-*"):
            viejo.unlink()
        c = a["carpeta"]

        # curso completo
        preparar_pagina(base / a["completo"]["html"], WEB / (c + "-" + "curso-completo.html"))
        copiar_pdf(base / a["completo"]["pdf_sin"], WEB / (c + "-" + "curso-completo.pdf"))
        copiar_pdf(base / a["completo"]["pdf_con"], WEB / (c + "-" + "curso-completo-soluciones.pdf"))
        if fuentes is None:
            txt = (base / a["completo"]["html"]).read_text(encoding="utf-8")
            fuentes = re.search(r'<style id="fuentes-incrustadas".*?</style>', txt, re.S).group(0)

        filas = []
        for p in a["partes"]:
            preparar_pagina(base / p["html"], WEB / (c + "-" + f'{p["slug"]}.html'))
            pdfs = ""
            if "pdf_sin" in p:
                copiar_pdf(base / p["pdf_sin"], WEB / (c + "-" + f'{p["slug"]}.pdf'))
                copiar_pdf(base / p["pdf_con"], WEB / (c + "-" + f'{p["slug"]}-soluciones.pdf'))
                pdfs = (f'<a class="chip pdf" href="{c}-{p["slug"]}.pdf">PDF</a>'
                        f'<a class="chip pdf sol" href="{c}-{p["slug"]}-soluciones.pdf">PDF con soluciones</a>')
            temas = "".join(
                f'<li><a href="{c}-curso-completo.html#{tid}" data-buscar="{e(t.lower())}">{e(t)}</a></li>'
                for tid, t in p["temas"])
            filas.append(
                f'<div class="parte"><div class="parte-cab"><a class="parte-tit" href="{c}-{p["slug"]}.html">{e(p["titulo"])}</a>'
                f'<span class="chips"><a class="chip" href="{c}-{p["slug"]}.html">web</a>{pdfs}</span></div>'
                f'<ul class="temas">{temas}</ul></div>')

        extras = []
        for x in a["extras"]:
            preparar_pagina(base / x["html"], WEB / (c + "-" + f'{x["slug"]}.html'))
            copiar_pdf(base / x["pdf_sin"], WEB / (c + "-" + f'{x["slug"]}.pdf'))
            copiar_pdf(base / x["pdf_con"], WEB / (c + "-" + f'{x["slug"]}-soluciones.pdf'))
            extras.append(
                f'<li><a class="extra-tit" href="{c}-{x["slug"]}.html">{e(x["titulo"])}</a>'
                f'<span class="chips"><a class="chip" href="{c}-{x["slug"]}.html">web</a>'
                f'<a class="chip pdf" href="{c}-{x["slug"]}.pdf">PDF</a>'
                f'<a class="chip pdf sol" href="{c}-{x["slug"]}-soluciones.pdf">PDF con soluciones</a></span></li>')
        extras_html = (f'<h3 class="r">Ejercicios para practicar</h3><ul class="extras">{"".join(extras)}</ul>'
                       if extras else "")

        info_html = infografias(a, base)

        n_temas = sum(len(p["temas"]) for p in a["partes"])
        pestanas.append(f'<a href="#{a["id"]}" class="c-{a["color"]}">{e(a["corto"])}</a>')
        tarjetas.append(f'''
<section class="sheet asignatura c-{a["color"]}" id="{a["id"]}">
  <span class="kicker">{e(a["nivel"])} · {n_temas} temas</span>
  <h2>{e(a["nombre"])}</h2>
  <div class="completo">
    <a class="boton" href="{c}-curso-completo.html">Abrir el curso completo</a>
    <span class="chips"><a class="chip pdf" href="{c}-curso-completo.pdf">PDF para imprimir</a><a class="chip pdf sol" href="{c}-curso-completo-soluciones.pdf">PDF con soluciones</a></span>
  </div>
  <div class="partes">{"".join(filas)}</div>
  {info_html}
  {extras_html}
</section>''')

    pagina = PORTADA.format(
        iconos=ICONOS_PORTADA, autor=AUTOR, cc=CC_URL, fuentes=fuentes, curso=CURSO, pestanas="\n  ".join(pestanas), tarjetas="\n".join(tarjetas))
    (WEB / "index.html").write_text(pagina, encoding="utf-8")
    (WEB / ".nojekyll").write_text("", encoding="utf-8")
    print("Web generada en", WEB)


PORTADA = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Apuntes de Matemáticas</title>
<meta name="description" content="Apuntes de Matemáticas (1º ESO), Matemáticas B (4º ESO), Matemáticas I (1º Bachillerato), Matemáticas II y Matemáticas Aplicadas a las CCSS II (2º Bachillerato): teoría, ejemplos y ejercicios resueltos.">
{iconos}{fuentes}
<style>
@font-face{{font-family:"BarFix";src:local("Arial"),local("Helvetica"),local("Roboto"),local("DejaVu Sans");unicode-range:U+007C}}
:root{{
  --desk:#e6ebef; --paper:#fbfcf8; --grid:#d5e4ee; --grid2:#bfd3e1; --margin:#ef9a9a;
  --ink:#24429c; --teal:#0e7c86; --red:#cf3535; --green:#1d8655; --violet:#7a46b8; --pencil:#5a5f68;
  --hl:#fff07a; --postit:#fff4a3; --shadow:rgba(30,40,60,.16);
  --f-body:"BarFix","Patrick Hand","Comic Sans MS","Segoe Print",cursive;
  --f-head:"Kalam","Patrick Hand","Comic Sans MS",cursive;
  --f-note:"Caveat","Kalam","Comic Sans MS",cursive;
}}
@media (prefers-color-scheme: dark){{:root:not([data-theme="light"]){{
  --desk:#10141c; --paper:#1b2130; --grid:#262f42; --grid2:#303c54; --margin:#7c3a46;
  --ink:#9fc2ff; --teal:#6fd3dc; --red:#ff8d88; --green:#79dba6; --violet:#c9a7ff; --pencil:#aeb6c4;
  --hl:rgba(255,226,70,.30); --postit:#4a4424; --shadow:rgba(0,0,0,.5); color-scheme:dark }}}}
:root[data-theme="dark"]{{
  --desk:#10141c; --paper:#1b2130; --grid:#262f42; --grid2:#303c54; --margin:#7c3a46;
  --ink:#9fc2ff; --teal:#6fd3dc; --red:#ff8d88; --green:#79dba6; --violet:#c9a7ff; --pencil:#aeb6c4;
  --hl:rgba(255,226,70,.30); --postit:#4a4424; --shadow:rgba(0,0,0,.5); color-scheme:dark }}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
@media (prefers-reduced-motion: reduce){{html{{scroll-behavior:auto}}}}
body{{margin:0;background:var(--desk);color:var(--ink);font-family:var(--f-body);font-size:20px;line-height:1.5;
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:0 48px}}
a{{color:inherit}}
a:focus-visible,input:focus-visible{{outline:3px dashed var(--red);outline-offset:3px}}
.c-violet{{--acc:var(--violet)}} .c-red{{--acc:var(--red)}} .c-green{{--acc:var(--green)}} .c-ink{{--acc:var(--ink)}} .c-teal{{--acc:var(--teal)}}

.tabs{{position:sticky;top:0;z-index:5;background:var(--desk);display:flex;gap:6px;flex-wrap:wrap;justify-content:center;padding-block:10px 8px;max-width:940px;margin:0 auto}}
.tabs a{{font-family:var(--f-head);font-weight:700;font-size:16px;text-decoration:none;color:var(--acc,var(--ink));background:var(--paper);
  padding:4px 12px 2px;border:2px solid currentColor;border-radius:14px 4px 12px 5px/5px 12px 4px 14px;white-space:nowrap}}

.sheet{{position:relative;max-width:900px;margin:22px auto 0;background-color:var(--paper);
  background-image:linear-gradient(var(--grid2) 1px,transparent 1px),linear-gradient(90deg,var(--grid2) 1px,transparent 1px),
   linear-gradient(var(--grid) 1px,transparent 1px),linear-gradient(90deg,var(--grid) 1px,transparent 1px);
  background-size:100px 100px,100px 100px,20px 20px,20px 20px;
  box-shadow:0 1px 0 var(--grid2),0 8px 22px var(--shadow);border-radius:3px;padding:34px 34px 40px 74px;scroll-margin-top:60px}}
.sheet::before{{content:"";position:absolute;left:52px;top:0;bottom:0;width:2px;background:var(--margin);opacity:.8}}
.sheet::after{{content:"";position:absolute;left:14px;top:16px;bottom:16px;width:16px;
  background:radial-gradient(circle at 8px 10px,var(--desk) 5px,transparent 6px) 0 0/16px 40px repeat-y}}
@media (max-width:620px){{.sheet{{padding:26px 16px 30px 40px}}.sheet::before{{left:30px}}.sheet::after{{left:6px;width:14px;background-size:14px 34px}}body{{font-size:18px}}}}

h1,h2,h3{{font-family:var(--f-head);font-weight:700;line-height:1.15;margin:0;text-wrap:balance}}
h1{{font-size:clamp(34px,6vw,54px);color:var(--violet)}}
h2{{font-size:clamp(26px,4.4vw,36px);text-transform:uppercase;letter-spacing:1.5px;color:var(--acc);margin-top:4px}}
h3{{font-size:21px;text-transform:uppercase;letter-spacing:1px;margin:26px 0 8px;text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:6px}}
h3.r{{color:var(--red)}}
h3.v{{color:var(--violet)}}
.etq-rev{{display:inline-block;font-family:var(--f-head);font-size:14px;letter-spacing:.5px;text-transform:none;color:#fff;background:var(--green);
  padding:1px 9px 0;border-radius:10px 4px 9px 4px;vertical-align:middle;text-decoration:none}}
.kicker{{font-family:var(--f-note);font-size:24px;color:var(--pencil);display:block}}
.date{{position:absolute;right:26px;top:12px;font-family:var(--f-note);font-size:21px;color:var(--pencil)}}
.hl{{background:linear-gradient(transparent 45%,var(--hl) 45%,var(--hl) 92%,transparent 92%);padding:0 3px}}
p{{margin:8px 0;max-width:68ch}}

.buscador{{margin:18px 0 4px;display:flex;flex-wrap:wrap;gap:8px;align-items:center}}
.buscador label{{font-family:var(--f-note);font-size:23px;color:var(--red)}}
.buscador input{{font:inherit;color:var(--ink);background:transparent;border:none;border-bottom:2px solid var(--ink);padding:2px 4px;min-width:0;flex:1 1 220px;max-width:420px}}
.sin-resultados{{font-family:var(--f-note);font-size:22px;color:var(--pencil);max-width:900px;margin:18px auto 0;text-align:center}}

.indice{{list-style:none;padding:0;margin:14px 0 0;display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(220px,1fr))}}
.indice a{{display:block;text-decoration:none;color:var(--acc);border:2.2px solid currentColor;padding:8px 14px;
  border-radius:255px 14px 225px 14px/14px 225px 14px 255px;font-family:var(--f-head);font-weight:700;line-height:1.2}}
.indice a small{{display:block;font-family:var(--f-note);font-weight:500;font-size:20px;color:var(--pencil)}}
.indice a:hover{{background:color-mix(in srgb,var(--acc) 8%,transparent)}}

.completo{{display:flex;flex-wrap:wrap;gap:10px 14px;align-items:center;margin:14px 0 6px}}
.boton{{font-family:var(--f-head);font-weight:700;font-size:19px;text-decoration:none;background:var(--postit);color:var(--ink);
  padding:6px 16px 4px;transform:rotate(-1.2deg);box-shadow:1px 3px 0 var(--shadow);display:inline-block}}
.boton:hover{{transform:rotate(0)}}
.chips{{display:inline-flex;flex-wrap:wrap;gap:6px}}
.chip{{font-family:var(--f-head);font-weight:700;font-size:15px;text-decoration:none;color:var(--ink);
  border:1.8px solid currentColor;padding:1px 10px 0;border-radius:12px 4px 10px 5px/5px 10px 4px 12px;white-space:nowrap;background:var(--paper)}}
.chip.pdf{{color:var(--pencil)}} .chip.sol{{color:var(--green)}}
.chip:hover,.parte-tit:hover,.temas a:hover,.extra-tit:hover{{text-decoration:underline}}

.partes{{display:grid;gap:4px;margin-top:10px}}
.parte{{padding:10px 0 4px;border-top:1.5px dashed var(--grid2)}}
.parte-cab{{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:baseline}}
.parte-tit{{font-family:var(--f-head);font-weight:700;font-size:21px;text-decoration:none;color:var(--acc)}}
.temas{{list-style:none;margin:4px 0 0;padding:0}}
.temas li{{padding-left:26px;position:relative;margin:2px 0}}
.temas li::before{{content:"→";position:absolute;left:0;color:var(--red)}}
.temas a{{text-decoration:none}}
.temas li.oculto,.parte.oculto,.asignatura.oculto,.extras li.oculto{{display:none}}
.temas a mark{{background:var(--hl);color:inherit;padding:0 2px}}
.extras{{list-style:none;padding:0;margin:6px 0 0;display:grid;gap:8px}}
.extras li{{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:baseline}}
.extra-tit{{font-family:var(--f-head);font-weight:700;font-size:19px;text-decoration:none}}
.pie{{max-width:900px;margin:26px auto 0;text-align:center;font-family:var(--f-note);font-size:21px;color:var(--pencil)}}
/* foto del avatar pegada en la libreta con cinta adhesiva */
.foto{{float:right;position:relative;width:170px;margin:30px 0 10px 22px;padding:7px 7px 9px;background:#fff;
  box-shadow:0 2px 0 var(--grid2),0 6px 16px var(--shadow);transform:rotate(2.5deg)}}
.foto img{{display:block;width:100%;height:auto}}
.foto::before{{content:"";position:absolute;top:-11px;left:50%;width:74px;height:22px;margin-left:-37px;
  background:color-mix(in srgb,var(--hl) 70%,transparent);transform:rotate(-4deg);box-shadow:0 1px 2px var(--shadow)}}
:root[data-theme="dark"] .foto{{background:#e9edf3}}
@media (prefers-color-scheme: dark){{:root:not([data-theme="light"]) .foto{{background:#e9edf3}}}}
@media (max-width:820px){{.foto{{width:140px}}}}
@media (max-width:620px){{.foto{{float:none;width:150px;margin:30px auto 16px;padding:6px 6px 8px;transform:rotate(-2deg)}}.foto::before{{width:62px;height:19px;margin-left:-31px;top:-10px}}}}
.indice{{clear:both}}
.licencia-portada{{max-width:900px;margin:14px auto 0;padding:0 16px;text-align:center;font:13px/1.45 system-ui,-apple-system,sans-serif;color:var(--pencil)}} .licencia-portada a{{color:inherit}}
@media print{{.tabs,.buscador{{display:none}}body{{background:#fff}}.sheet{{box-shadow:none;break-inside:avoid}}}}
</style>
</head>
<body>
<nav class="tabs" aria-label="Asignaturas">
  <a href="#inicio">Inicio</a>
  {pestanas}
</nav>

<header class="sheet" id="inicio">
  <span class="date">curso {curso}</span>
  <figure class="foto"><img src="icon-512.png" width="512" height="512" alt="Avatar del profesor delante de la pizarra, con la clase detrás"></figure>
  <span class="kicker">mi libreta de clase</span>
  <h1>Apuntes de Matemáticas</h1>
  <p>Teoría, ejemplos y ejercicios resueltos, <span class="hl">ordenados como los vemos en clase</span>. Cada tema se puede leer en la web (las soluciones se despliegan al pulsar) o descargar en PDF para imprimir, con o sin soluciones.</p>
  <ul class="indice">
    <li class="c-ink"><a href="#eso1">Matemáticas<small>1º ESO</small></a></li>
    <li class="c-violet"><a href="#eso4">Matemáticas B<small>4º ESO</small></a></li>
    <li class="c-teal"><a href="#mat1">Matemáticas I<small>1º Bachillerato</small></a></li>
    <li class="c-red"><a href="#mat2">Matemáticas II<small>2º Bachillerato</small></a></li>
    <li class="c-green"><a href="#ccss2">Matemáticas Aplicadas a las CCSS II<small>2º Bachillerato</small></a></li>
  </ul>
  <div class="buscador">
    <label for="buscar">¿Buscas un tema?</label>
    <input id="buscar" type="search" placeholder="derivadas, matrices, trigonometría…" autocomplete="off">
  </div>
</header>
{tarjetas}
<p class="sin-resultados" id="sinRes" hidden>No encuentro ningún tema con ese nombre.</p>
<p class="pie">Si encuentras una errata, avísame en clase ✎</p>
<p class="licencia-portada">© {autor} · Estos apuntes tienen licencia <a rel="license" href="{cc}">Creative Commons BY-NC-SA 4.0</a>: puedes compartirlos y adaptarlos citando al autor, sin uso comercial y con la misma licencia. No cubre los enunciados de la PAU (Universidad de Oviedo) ni los recortes de libros (los «Ejercicios del libro» de Matemáticas II son de «Unas matemáticas para todos»), que conservan sus derechos. Matemáticas II se basa también en «Unas matemáticas para todos» y en «Matemáticas II» del Departamento de Matemáticas del IES Llanera.</p>

<script>
(function(){{
  var input=document.getElementById('buscar'), sinRes=document.getElementById('sinRes');
  function norm(t){{return t.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'');}}
  input.addEventListener('input',function(){{
    var q=norm(input.value.trim()), total=0;
    document.querySelectorAll('.asignatura').forEach(function(sec){{
      var visibles=0;
      sec.querySelectorAll('.parte').forEach(function(p){{
        var n=0;
        p.querySelectorAll('.temas li').forEach(function(li){{
          var ok=!q||norm(li.textContent).indexOf(q)>-1; li.classList.toggle('oculto',!ok); if(ok)n++;
        }});
        var titOk=q&&norm(p.querySelector('.parte-tit').textContent).indexOf(q)>-1;
        if(titOk){{p.querySelectorAll('.temas li').forEach(function(li){{li.classList.remove('oculto');}});n=1;}}
        p.classList.toggle('oculto',!!q&&n===0); visibles+=n;
      }});
      sec.querySelectorAll('.extras li').forEach(function(li){{
        var ok=!q||norm(li.textContent).indexOf(q)>-1; li.classList.toggle('oculto',!ok); if(ok&&q)visibles++;
      }});
      if(q&&norm(sec.querySelector('h2').textContent).indexOf(q)>-1){{
        sec.querySelectorAll('.oculto').forEach(function(el){{el.classList.remove('oculto');}}); visibles=1;
      }}
      sec.classList.toggle('oculto',!!q&&visibles===0); total+=visibles;
    }});
    sinRes.hidden=!q||total>0;
  }});
}})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    construir()

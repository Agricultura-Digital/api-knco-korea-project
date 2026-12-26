#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Diagnóstico de comunicación de las cinco estaciones KNCO en terreno.

Guarda este archivo en la raíz del repositorio. Requiere Python 3.10 o posterior.
Instalación en Windows (una vez): python -m pip install matplotlib tzdata
Uso normal:                        python actualizar_knco.py
Actualizar también la sección 1.2: python actualizar_knco.py --readme
Repetir cada hora hasta Ctrl+C:    python actualizar_knco.py --cada-minutos 60
Prueba sin conexión ni clave:      python actualizar_knco.py --demo

Pega la clave con el botón Pegar o Ctrl+V. Los asteriscos y el contador confirman
la entrada. La clave se pide en cada ejecución real y no se escribe en el disco.
El diagnóstico usa las horas de observación, no las de recepción del servidor.
"""

from __future__ import annotations

import argparse
import getpass
import http.client
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import warnings
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

RAIZ = Path(__file__).resolve().parent
IMAGEN = RAIZ / "imagenes" / "estado-estaciones01.png"
EJEMPLO = RAIZ / "ejemplo-knco.png"
SERVIDOR = "knssm.signit.co.kr"
ESTACIONES = {
    "KSS25A0001": "Santa Rosa",
    "KSS25A0002": "Los Peumos",
    "KSS25A0003": "INDEF",
    "KSS25A0008": "Las Nieves",
    "KSS25A0010": "Las Nieves",
}
UTC = timezone.utc
VENTANA = timedelta(hours=168)
TOLERANCIA = timedelta(minutes=15)
DIAS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")
VERDE, ROJO, AMARILLO, GRIS = "#238565", "#D54F55", "#E5AD2F", "#E5E8EC"
TINTA, SECUNDARIO, OCRE = "#222A2B", "#566164", "#946704"


class ErrorConsulta(RuntimeError):
    """Un historial no pudo verificarse. No se publica un diagnóstico parcial."""


def iso_utc(fecha):
    return fecha.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def consultar(clave, equipo, inicio, corte):
    """GET directo al servidor de KNCO. Solo la cabecera contiene la clave."""
    parametros = urlencode({"from": iso_utc(inicio), "to": iso_utc(corte), "limit": 10000})
    ruta = f"/v1/devices/{equipo}/sensors/history?{parametros}"
    for intento in range(3):
        conexion = http.client.HTTPSConnection(SERVIDOR, timeout=25)
        try:
            conexion.request("GET", ruta, headers={"X-API-Key": clave, "Accept": "application/json"})
            respuesta = conexion.getresponse()
            estado = respuesta.status
            if estado == 200:
                try:
                    return json.loads(respuesta.read())
                except ValueError:
                    raise ErrorConsulta(f"{equipo} devolvió un JSON inválido.") from None
            if estado == 401:
                raise RuntimeError("KNCO rechazó la API Key (HTTP 401). Revisa la clave.")
            if estado == 403:
                raise RuntimeError(f"Acceso denegado para {equipo} (HTTP 403).")
            if estado not in (408, 429, 500, 502, 503, 504):
                raise ErrorConsulta(f"Error HTTP {estado} al consultar {equipo}.")
            problema = f"HTTP {estado}"
        except (OSError, http.client.HTTPException):
            problema = "fallo de conexión con KNCO"
        finally:
            conexion.close()
        if intento < 2:
            time.sleep(2 ** intento)
    raise ErrorConsulta(f"{equipo} sin respuesta válida tras tres intentos ({problema}).")


def historial(clave, equipo, inicio, corte, nivel=0):
    """Recupera las horas de observación únicas, ordenadas y en UTC."""
    datos = consultar(clave, equipo, inicio, corte)
    if not isinstance(datos, dict) or datos.get("error") or datos.get("device") != equipo:
        raise ErrorConsulta(f"La respuesta de KNCO no corresponde a {equipo}.")
    filas = datos.get("readings")
    if not isinstance(filas, list) or datos.get("count", len(filas)) != len(filas):
        raise ErrorConsulta(f"El historial de {equipo} está incompleto o tiene otro formato.")
    if not isinstance(datos.get("truncated"), bool):
        raise ErrorConsulta(f"Falta un indicador de truncamiento válido en {equipo}.")
    if datos["truncated"]:
        # Consultar ambos tramos con un segundo de solapamiento y eliminar duplicados.
        if nivel >= 6 or (corte - inicio).total_seconds() < 4:
            raise ErrorConsulta(f"El servidor sigue recortando el historial de {equipo}.")
        medio = (inicio + (corte - inicio) / 2).replace(microsecond=0)
        a = historial(clave, equipo, inicio, medio + timedelta(seconds=1), nivel + 1)
        b = historial(clave, equipo, medio, corte, nivel + 1)
        return sorted(set(a).union(b))

    fechas = set()
    for fila in filas:
        try:
            fecha = datetime.fromisoformat(fila["observed_at"].replace("Z", "+00:00"))
            if fecha.tzinfo is None:
                raise ValueError
            fecha = fecha.astimezone(UTC)
        except (KeyError, TypeError, AttributeError, ValueError, OverflowError):
            raise ErrorConsulta(f"Hay una fecha observed_at inválida en {equipo}.") from None
        if inicio <= fecha <= corte:
            fechas.add(fecha)
    if filas and not fechas:
        raise ErrorConsulta(f"KNCO entregó fechas fuera del intervalo para {equipo}.")
    return sorted(fechas)


def tramos(fechas, inicio, corte):
    """Cada laguna abarca el intervalo completo. Exactamente 15 min aún es continuo."""
    if not fechas:
        return [(inicio, corte, GRIS)]
    resultado = [(inicio, fechas[0], GRIS)]
    desde = fechas[0]
    for anterior, actual in zip(fechas, fechas[1:]):
        if actual - anterior > TOLERANCIA:
            resultado.extend([(desde, anterior, VERDE), (anterior, actual, ROJO)])
            desde = actual
    ultima = fechas[-1]
    if corte - ultima > TOLERANCIA:
        resultado.extend([(desde, ultima, VERDE), (ultima, corte, AMARILLO)])
    else:
        resultado.append((desde, corte, VERDE))
    return [(a, b, color) for a, b, color in resultado if b > a]


def duracion(intervalo):
    minutos, segundos = divmod(int(intervalo.total_seconds()), 60)
    if minutos == 15 and segundos:
        return f"15 min {segundos} s"
    horas, m = divmod(minutos, 60)
    d, h = divmod(horas, 24)
    return " ".join(f"{n} {u}" for n, u in ((d, "d"), (h, "h"), (m, "min")) if n) or "0 min"


def desfase(fecha):
    horas = int(fecha.utcoffset().total_seconds() / 3600)
    return f"UTC{horas:+d}".replace("-", "−")


def generar_png(datos, inicio, corte, zona, demo=False):
    """Dibuja las barras sobre un eje de tiempo real y rotula las fechas en Chile."""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from matplotlib.patches import Rectangle

    ancho, alto = 2048, 850
    izq, der, derecha = 415, 1732, 1893
    f = Figure(figsize=(ancho / 100, alto / 100), dpi=100, facecolor="white")
    lienzo = FigureCanvasAgg(f)
    ax = f.add_axes([0, 0, 1, 1], xlim=(0, ancho), ylim=(alto, 0))
    ax.set_axis_off()

    def texto(x, y, cadena, px=21, color=TINTA, alinear="left", negrita=False):
        ax.text(x, y, cadena, fontsize=px * 0.72, color=color, ha=alinear, va="center",
                fontfamily="DejaVu Sans", fontweight="bold" if negrita else "normal", zorder=4)

    def rect(x, y, w, h, color):
        ax.add_patch(Rectangle((x, y), w, h, facecolor=color, linewidth=0, antialiased=False))

    def posicion(momento):
        return izq + (der - izq) * ((momento - inicio) / (corte - inicio))

    local_a, local_b = inicio.astimezone(zona), corte.astimezone(zona)
    huso = desfase(local_b)
    if local_a.utcoffset() != local_b.utcoffset():
        huso = f"{desfase(local_a)} a {huso}"
    texto(izq, 47, "Continuidad de envíos por estación KNCO y predio", 36, negrita=True)
    texto(izq, 93, f"Últimos 7 días   ·   {local_a:%d/%m/%Y %H:%M:%S}  →  {local_b:%d/%m/%Y %H:%M:%S}"
                    f"   ·   Hora de Chile ({huso})", 22, SECUNDARIO)
    if demo:
        rect(64, 29, 304, 48, "#FFF1D5")
        texto(216, 53, "DATOS SIMULADOS", 21, OCRE, "center", True)
    texto(izq - 18, 151, "EQUIPO   /   PREDIO", 17, SECUNDARIO, "right", True)
    texto(derecha, 151, "ÚLTIMA LECTURA", 17, SECUNDARIO, "center", True)

    # Usar las medianoches locales. Una jornada puede tener 23 o 25 horas.
    dias = [inicio]
    fecha = local_a.date() + timedelta(days=1)
    while fecha <= local_b.date():
        medianoche = datetime.combine(fecha, datetime.min.time(), tzinfo=zona).astimezone(UTC)
        if inicio < medianoche < corte:
            dias.append(medianoche)
        fecha += timedelta(days=1)
    dias.append(corte)
    for a, b in zip(dias, dias[1:]):
        centro = (posicion(a) + posicion(b)) / 2
        ancho_dia = posicion(b) - posicion(a)
        dia = a.astimezone(zona)
        if ancho_dia >= 68:
            nombre = DIAS[dia.weekday()]
            texto(centro, 606, nombre if ancho_dia > 119 else nombre[:3], 19, SECUNDARIO, "center")
            texto(centro, 633, dia.strftime("%d/%m"), 19, SECUNDARIO, "center")
    for instante in dias:
        x = posicion(instante)
        ax.plot([x, x], [175, 574], color="#BCC5C9", linewidth=0.8, alpha=0.52, zorder=2)
    ax.plot([1760, 1760], [175, 574], color="#D8DDDF", linewidth=0.8)

    for i, (equipo, predio) in enumerate(ESTACIONES.items()):
        y = 214 + 80 * i
        fechas = datos[equipo]
        texto(izq - 18, y, f"{equipo}   |   {predio}", 21, TINTA, "right", True)
        for a, b, color in tramos(fechas, inicio, corte):
            x0, x1 = posicion(a), posicion(b)
            rect(x0, y - 23, x1 - x0, 46, color)
        if not fechas:
            texto((izq + der) / 2, y, "Sin registros en los últimos 7 días", 19, SECUNDARIO, "center")
            texto(derecha, y, "Sin registros", 21, SECUNDARIO, "center", True)
            continue
        if posicion(fechas[0]) - izq > 405:
            primera = fechas[0].astimezone(zona)
            texto((izq + posicion(fechas[0])) / 2, y, f"Sin registros hasta el {primera:%d/%m, %H:%M:%S}",
                  18, SECUNDARIO, "center")
        ultima = fechas[-1].astimezone(zona)
        demora = corte - fechas[-1]
        atraso = demora > TOLERANCIA
        texto(derecha, y - (19 if atraso else 11), ultima.strftime("%H:%M:%S"), 23,
              OCRE if atraso else VERDE, "center", True)
        texto(derecha, y + (5 if atraso else 14), ultima.strftime("%d/%m/%Y"), 17, SECUNDARIO, "center")
        if atraso:
            texto(derecha, y + 27, "Sin retorno · " + duracion(demora), 16, OCRE, "center")

    for x, color, etiqueta in [(izq, VERDE, "Lecturas continuas"), (654, ROJO, "Laguna entre lecturas"),
                                (930, AMARILLO, "Sin retorno tras la última lectura"),
                                (1320, GRIS, "Antes del primer registro del período")]:
        rect(x, 688, 26, 13, color)
        texto(x + 37, 694, etiqueta, 19)
    n = sum(map(len, datos.values()))
    texto(izq, 749, "Se marca el intervalo completo cuando pasan más de 15 min entre lecturas o desde la última hasta el corte.",
          18, SECUNDARIO)
    texto(izq, 781, "El gris indica que aún no hay lecturas en el período. La hora de corte es la misma para las cinco estaciones.",
          18, SECUNDARIO)
    fuente = "Ejemplo con datos simulados" if demo else "Fuente: API KNCO"
    total = f"{n:,}".replace(",", ".")
    texto(izq, 813, f"{fuente}   ·   {total} lecturas únicas   ·   5 estaciones   ·   168 horas   ·   Corte: "
                    f"{DIAS[local_b.weekday()].lower()} {local_b:%d/%m/%Y, %H:%M:%S} h", 18, SECUNDARIO)
    salida = io.BytesIO()
    lienzo.print_png(salida)
    return salida.getvalue()


def preparar_readme(ruta, inicio, corte, zona):
    """Modifica únicamente fecha, descripción, período y texto alternativo de 1.2."""
    original = ruta.read_bytes().decode("utf-8")
    marca_a, marca_b = '<a id="comunicacion-semanal"></a>', '<a id="estado-actual"></a>'
    if original.count(marca_a) != 1 or original.count(marca_b) != 1:
        raise RuntimeError("No se reconocieron los límites de la sección 1.2 del README.")
    i, j = original.index(marca_a), original.index(marca_b)
    bloque = original[i:j]
    a, b = inicio.astimezone(zona), corte.astimezone(zona)
    fecha = b.strftime("%d/%m/%Y").replace("/", "%2F")
    periodo = (f"**Período mostrado:** del {a:%d/%m/%Y %H:%M:%S} ({desfase(a)}) al "
               f"{b:%d/%m/%Y %H:%M:%S} ({desfase(b)}), hora de Chile. "
               f"**Corte del reporte:** {DIAS[b.weekday()].lower()} {b:%d/%m/%Y a las %H:%M:%S} h.")
    cambios = [
        (r"(?<=Última_revisión-)[^\s)]+(?=-007ec6)", fecha),
        (r"(?m)^El siguiente gráfico muestra la continuidad[^\r\n]*",
         "El siguiente gráfico muestra la continuidad de las lecturas de las cinco estaciones en terreno durante las últimas 168 horas."),
        (r"(?m)^\*\*Período mostrado:\*\*[^\r\n]*", periodo),
        (r'(?<=src="./imagenes/estado-estaciones01\.png" alt=")[^"]*',
         f"Continuidad de envíos de las cinco estaciones KNCO del {a:%d/%m/%Y} al {b:%d/%m/%Y}"),
    ]
    for patron, reemplazo in cambios:
        bloque, cantidad = re.subn(patron, lambda _: reemplazo, bloque)
        if cantidad != 1:
            raise RuntimeError("La estructura de la sección 1.2 cambió. Revisa el README o ejecuta sin --readme.")
    return (original[:i] + bloque + original[j:]).encode("utf-8")


def guardar(ruta, contenido):
    """Reemplaza el destino solo una vez terminada la escritura temporal."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=ruta.parent, delete=False) as f:
        tmp = Path(f.name)
    try:
        tmp.write_bytes(contenido)
        tmp.chmod((ruta.stat().st_mode & 0o777) if ruta.exists() else 0o644)
        tmp.replace(ruta)
    finally:
        tmp.unlink(missing_ok=True)


def ejemplo(inicio):
    """Datos ficticios para comprobar los cuatro colores sin llamar al servidor."""
    datos = {}
    for i, equipo in enumerate(ESTACIONES):
        fechas = []
        for m in range(3 + i, 7 * 1440, 10):
            dia, minuto = divmod(m, 1440)
            if ((i == 0 and 2400 < m < 2420) or
                (i == 1 and (minuto < 380 or m > 7 * 1440 - 95)) or
                (i == 2 and (m < 3400 or (dia == 4 and 520 < minuto < 750))) or
                (i == 3 and m in (1026, 4026, 4036, 7206)) or
                (i == 4 and 470 < minuto < 850)):
                continue
            fechas.append(inicio + timedelta(minutes=m))
        datos[equipo] = fechas
    return datos


def contar_caracteres(valor):
    cantidad = len(valor.strip())
    return f"{cantidad} carácter" if cantidad == 1 else f"{cantidad} caracteres"


def clave_admisible(valor):
    # Comprobación de formato. Solo KNCO puede confirmar que la clave es válida.
    return bool(valor) and valor.isascii() and valor.isprintable()


def pedir_clave_ventana(ventana):
    """El portapapeles se lee solo cuando el usuario pide pegar la clave."""
    import tkinter as tk
    from tkinter import simpledialog, ttk

    class AccesoKNCO(simpledialog.Dialog):
        def body(self, master):
            self.resizable(False, False)
            caja = ttk.Frame(master, padding=(15, 12, 15, 4))
            caja.pack(fill="both", expand=True)
            ttk.Label(caja, text="API Key de KNCO", font="TkHeadingFont").pack(anchor="w")
            ttk.Label(caja, text="Copia la clave y pulsa Pegar o Ctrl+V.").pack(anchor="w", pady=(4, 11))

            fila = ttk.Frame(caja)
            fila.pack(fill="x")
            self.valor = tk.StringVar(master=self)
            self.campo = ttk.Entry(fila, textvariable=self.valor, show="*", width=36,
                                   exportselection=False, font="TkFixedFont")
            self.campo.pack(side="left", fill="x", expand=True)
            ttk.Button(fila, text="Pegar", width=9, command=self.pegar).pack(side="left", padx=(8, 4))
            ttk.Button(fila, text="Borrar", width=9, command=self.borrar).pack(side="left")
            self.estado = ttk.Label(caja, text="0 caracteres", foreground=SECUNDARIO)
            self.estado.pack(anchor="w", pady=(8, 8))
            ttk.Label(caja, text="La clave permanece oculta y el programa no la guarda.",
                      foreground=SECUNDARIO).pack(anchor="w")
            self.traza = self.valor.trace_add("write", self.actualizar)
            # Consumir el evento evita que el pegado normal de Tk añada otra copia.
            for evento in ("<<Paste>>", "<Control-v>", "<Control-V>", "<Shift-Insert>"):
                self.campo.bind(evento, self.pegar)
            for evento in ("<<Copy>>", "<<Cut>>"):
                self.campo.bind(evento, lambda _evento: "break")
            return self.campo

        def buttonbox(self):
            botones = ttk.Frame(self, padding=(20, 4, 20, 16))
            botones.pack(fill="x")
            self.consultar = ttk.Button(botones, text="Consultar", command=self.ok, state="disabled")
            self.consultar.pack(side="right")
            ttk.Button(botones, text="Cancelar", command=self.cancel).pack(side="right", padx=8)
            self.bind("<Return>", self.ok)
            self.bind("<Escape>", self.cancel)

        def actualizar(self, *_):
            valor = self.valor.get().strip()
            admisible = clave_admisible(valor)
            self.consultar.configure(state="normal" if admisible else "disabled")
            if valor and not admisible:
                self.estado.configure(text="Revisa la clave. Debe estar en una sola línea.", foreground="#AD352E")
            else:
                self.estado.configure(text=contar_caracteres(valor), foreground=VERDE if valor else SECUNDARIO)

        def pegar(self, evento=None):
            try:
                valor = self.clipboard_get().strip()
            except (tk.TclError, UnicodeError):
                valor = ""
            # Reemplazar siempre, incluso si ya había una clave escrita.
            self.valor.set(valor)
            if not valor:
                self.estado.configure(text="No hay texto para pegar. Vuelve a copiar la clave.", foreground="#AD352E")
            elif clave_admisible(valor):
                self.estado.configure(text=f"Clave pegada · {contar_caracteres(valor)}", foreground=VERDE)
            self.campo.icursor("end")
            self.campo.xview_moveto(1)
            self.campo.focus_set()
            return "break"

        def borrar(self):
            self.valor.set("")
            self.campo.focus_set()

        def validate(self):
            return clave_admisible(self.valor.get().strip())

        def apply(self):
            self.result = self.valor.get().strip()

        def cancel(self, evento=None):
            self.valor.trace_remove("write", self.traza)
            self.valor.set("")
            super().cancel(evento)

    return AccesoKNCO(ventana, "KNCO · Comunicación de estaciones").result


def clave_consola_windows():
    """Alternativa para Windows si no hay Tk o se usa --consola."""
    import msvcrt
    print("Pega tu API Key con Ctrl+V o clic derecho. Enter confirma y Esc cancela.")
    caracteres = []
    try:
        while True:
            valor = "".join(caracteres)
            mascara = "*" * min(len(caracteres), 24)
            print(f"\r{mascara:<24}  {contar_caracteres(valor):<20}", end="", flush=True)
            tecla = msvcrt.getwch()  # Lee solo la consola activa, sin mostrar la entrada.
            if tecla in ("\r", "\n"):
                return valor.strip()
            if tecla == "\x1b":
                return None
            if tecla == "\x03":
                raise KeyboardInterrupt
            if tecla in ("\x00", "\xe0"):
                msvcrt.getwch()  # Segunda parte de una tecla de función.
            elif tecla == "\b":
                if caracteres:
                    caracteres.pop()
            elif tecla == "\x15":  # Ctrl+U
                caracteres.clear()
            elif tecla == "\x16":
                print("\nUsa clic derecho para pegar en esta consola.")
            elif tecla.isprintable():
                caracteres.append(tecla)
    finally:
        print()


def pedir_clave(ventana):
    if ventana is not None:
        clave = pedir_clave_ventana(ventana)
    elif os.name == "nt" and sys.stdin and sys.stdin.isatty() and sys.stdin is sys.__stdin__:
        clave = clave_consola_windows()
    else:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            try:
                clave = getpass.getpass("Pega tu API Key de KNCO y pulsa Enter (entrada oculta): ")
            except (getpass.GetPassWarning, EOFError):
                raise RuntimeError("Abre el programa desde una terminal que admita entrada oculta.") from None
    if clave is None:
        return None
    clave = clave.strip()
    if not clave_admisible(clave):
        raise RuntimeError("Ingresa una API Key válida.")
    if ventana is None:
        print(f"Clave recibida · {contar_caracteres(clave)}.")
    return clave


def actualizar(args, zona, clave):
    """Una actualización completa. Todas las estaciones comparten el corte."""
    corte = datetime.now(UTC).replace(microsecond=0)
    inicio = corte - VENTANA
    destino = EJEMPLO if args.demo else IMAGEN
    if args.readme:
        ruta = RAIZ / args.readme
        if ruta.resolve().parent != RAIZ or ruta.suffix.lower() != ".md":
            raise RuntimeError("Selecciona un README .md de la misma carpeta que el programa.")
        if not ruta.is_file():
            raise RuntimeError(f"No se encontró {ruta.name}. Usa --readme con el nombre de tu archivo .md.")
    if args.demo:
        datos = ejemplo(inicio)
    else:
        datos = {}
        for equipo, predio in ESTACIONES.items():
            print(f"Consultando {predio} ({equipo})...", flush=True)
            datos[equipo] = historial(clave, equipo, inicio, corte)
            print(f"  {len(datos[equipo])} lecturas únicas.", flush=True)
    png = generar_png(datos, inicio, corte, zona, args.demo)
    if args.readme:
        contenido = preparar_readme(ruta, inicio, corte, zona)
    guardar(destino, png)
    if args.readme:
        try:
            guardar(ruta, contenido)
        except OSError:
            raise RuntimeError(f"Se guardó el PNG, pero no se pudo escribir {ruta.name}.") from None
    return destino


def ejecutar(args, ventana):
    try:
        zona = ZoneInfo("America/Santiago")
        import matplotlib
        matplotlib.use("Agg")
    except (ZoneInfoNotFoundError, ImportError):
        raise RuntimeError("Instala las dependencias con python -m pip install matplotlib tzdata") from None
    clave = None
    if not args.demo:
        clave = pedir_clave(ventana)
        if clave is None:
            return None
    try:
        if not args.cada_minutos:
            return actualizar(args, zona, clave)
        # En modo continuo se mantiene una sola clave en memoria hasta cerrar.
        while True:
            try:
                destino = actualizar(args, zona, clave)
                print(f"Informe actualizado a las {datetime.now(zona):%H:%M:%S} en {destino}")
            except ErrorConsulta as exc:
                print(f"{exc} Se conserva el informe anterior.", file=sys.stderr)
            print(f"Próxima consulta en {args.cada_minutos} min. Para terminar, presiona Ctrl+C.", flush=True)
            time.sleep(args.cada_minutos * 60)
    finally:
        del clave


def abrir_ventana():
    try:
        import tkinter as tk
    except ImportError:
        return None
    try:
        raiz = tk.Tk()
        raiz.withdraw()
        return raiz
    except tk.TclError:
        return None


def mostrar_png(ventana, ruta):
    """Muestra el PNG completo y lo ajusta al tamaño de la ventana."""
    import tkinter as tk
    from PIL import Image, ImageTk

    with Image.open(ruta) as png:
        imagen = png.convert("RGB")

    ancho, alto = ventana.winfo_screenwidth(), ventana.winfo_screenheight()

    def ajustar(w, h):
        escala = min(w / imagen.width, h / imagen.height)
        return max(1, round(imagen.width * escala)), max(1, round(imagen.height * escala))

    w, h = ajustar(min(imagen.width, ancho * 0.94), alto * 0.85)
    ventana.title("KNCO · Comunicación de estaciones")
    ventana.geometry(f"{w}x{h}+{(ancho - w) // 2}+{(alto - h) // 2}")
    cuadro = tk.Label(ventana, bg="white", bd=0, highlightthickness=0)
    cuadro.place(relwidth=1, relheight=1)

    def mostrar(tamano):
        if getattr(cuadro, "tamano", None) != tamano:
            foto = ImageTk.PhotoImage(imagen.resize(tamano), master=ventana)
            cuadro.configure(image=foto)
            cuadro.foto = foto  # Tk necesita conservar la referencia mientras se ve la imagen.
            cuadro.tamano = tamano

    mostrar((w, h))
    cuadro.bind("<Configure>", lambda evento: mostrar(ajustar(evento.width, evento.height)))
    ventana.protocol("WM_DELETE_WINDOW", ventana.quit)
    ventana.bind("<Escape>", lambda _evento: ventana.quit())
    ventana.deiconify()
    ventana.lift()
    ventana.attributes("-topmost", True)
    ventana.after(400, lambda: ventana.attributes("-topmost", False))
    ventana.mainloop()


def abrir_imagen(ruta, ventana=None):
    """Usa la ventana de KNCO si está disponible y el visor del sistema como respaldo."""
    raiz = ventana if ventana is not None else abrir_ventana()
    if raiz is not None:
        import tkinter as tk
        try:
            mostrar_png(raiz, ruta)
            return
        except (ImportError, OSError, RuntimeError, ValueError, tk.TclError) as exc:
            print(f"Aviso: se usará el visor del sistema. {exc}", file=sys.stderr)
        finally:
            if ventana is None:
                raiz.destroy()

    try:
        if os.name == "nt":
            os.startfile(str(ruta))
        else:
            comando = "open" if sys.platform == "darwin" else "xdg-open"
            subprocess.Popen([comando, str(ruta)])
    except OSError as exc:
        print(f"Aviso: no se pudo abrir la imagen guardada. {exc}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="Continuidad de las cinco estaciones KNCO en las últimas 168 horas.")
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--demo", action="store_true", help="Crea un ejemplo aparte sin acceso a KNCO.")
    grupo.add_argument("--readme", nargs="?", const="README.md", metavar="ARCHIVO",
                       help="Actualiza también la sección 1.2 de README.md o del archivo indicado.")
    parser.add_argument("--consola", action="store_true", help="Pide la clave en la terminal, sin ventanas.")
    parser.add_argument("--cada-minutos", type=int, metavar="N",
                        help="Repite la actualización cada N minutos hasta pulsar Ctrl+C.")
    args = parser.parse_args()
    if args.cada_minutos is not None and (args.cada_minutos < 1 or args.demo):
        parser.error("--cada-minutos requiere un entero positivo y no se usa con --demo.")
    ventana = None
    usar_ventana = (os.name == "nt" or sys.platform == "darwin" or
                    not sys.stdin or not sys.stdin.isatty())
    if usar_ventana and not args.consola and not args.demo:
        ventana = abrir_ventana()
        if ventana is not None:
            from tkinter import messagebox
    try:
        destino = ejecutar(args, ventana)
        if destino is None:
            print("Consulta cancelada.")
            return 0
        mensaje = f"Imagen guardada en\n{destino}"
        if args.readme:
            mensaje += f"\n\nSe actualizó la sección 1.2 de {args.readme}."
        print(mensaje)
        abrir_imagen(destino, ventana)
        return 0
    except (RuntimeError, OSError, ValueError, ImportError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        if ventana is not None:
            messagebox.showerror("KNCO · Error", str(exc), parent=ventana)
        return 1
    except KeyboardInterrupt:
        print("\nPrograma detenido.")
        return 0 if args.cada_minutos else 130
    finally:
        if ventana is not None:
            ventana.destroy()


if __name__ == "__main__":
    sys.exit(main())

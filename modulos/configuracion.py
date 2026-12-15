"""Módulo de configuración general de VACUNOS.

Carga y guarda preferencias persistentes en un archivo JSON dentro del directorio
de usuario (por ejemplo, tema claro u oscuro al iniciar la aplicación), actualiza
el diccionario de colores activo y muestra el apartado de ajustes y notificaciones.
"""
import json
import os
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

from interfaz.estilos import C, boton_primario, card, combo_moderno, pill_label


RUTA_CONFIGURACION = (
    Path(os.environ["APPDATA"]) / "VACUNOS" / "configuracion.json"
    if os.environ.get("APPDATA")
    else Path.home() / ".vacunos" / "configuracion.json"
)
PALETA_CLARA = C.copy()
PALETA_OSCURA = {
    **PALETA_CLARA,
    "bg_page": "#1b241e",
    "bg_card": "#253129",
    "bg_input": "#303e34",
    "header_dark": "#14271d",
    "header_mid": "#24543b",
    "accent": "#65d394",
    "accent_hover": "#79dfa5",
    "accent_fg": "#123020",
    "border": "#425248",
    "text_title": "#f1f5f2",
    "text_sub": "#c0cdc4",
    "pill_green_bg": "#1d3b2a",
    "pill_green_fg": "#a4e7b9",
    "pill_blue_bg": "#1d3043",
    "pill_blue_fg": "#a8d1ff",
    "pill_amber_bg": "#44351f",
    "pill_amber_fg": "#f2cd84",
    "pill_red_bg": "#452729",
    "pill_red_fg": "#ffb1b1",
    "retiro_bg": "#1d3b2a",
    "retiro_fg": "#a4e7b9",
    "retiro_border": "#477b59",
    "info_bg": "#1b2c3a",
    "info_fg": "#a8d1ff",
    "info_border": "#35516b",
    "sidebar": "#14201a",
    "sidebar_btn": "#25352b",
}
TEMAS = {
    "claro": PALETA_CLARA,
    "oscuro": PALETA_OSCURA,
}


def cargar_preferencias():
    try:
        with RUTA_CONFIGURACION.open("r", encoding="utf-8") as archivo:
            preferencias = json.load(archivo)
    except FileNotFoundError:
        return {"tema": "claro"}
    except (OSError, json.JSONDecodeError) as error:
        print("No se pudieron leer las preferencias:", error)
        return {"tema": "claro"}

    tema = preferencias.get("tema") if isinstance(preferencias, dict) else None
    if not isinstance(tema, str) or tema not in TEMAS:
        print("El tema guardado no es válido; se usará el tema claro.")
        tema = "claro"
    return {"tema": tema}


def guardar_preferencias(tema):
    if not isinstance(tema, str) or tema not in TEMAS:
        raise ValueError(f"Tema no válido: {tema}")
    RUTA_CONFIGURACION.parent.mkdir(parents=True, exist_ok=True)
    with RUTA_CONFIGURACION.open("w", encoding="utf-8") as archivo:
        json.dump({"tema": tema}, archivo, ensure_ascii=False, indent=2)


def aplicar_tema(tema):
    if not isinstance(tema, str) or tema not in TEMAS:
        raise ValueError(f"Tema no válido: {tema}")
    C.update(TEMAS[tema])


def mostrar_configuracion(contenedor):
    for widget in contenedor.winfo_children():
        widget.destroy()

    pagina = tk.Frame(contenedor, bg=C["bg_page"])
    pagina.pack(fill="both", expand=True)
    tk.Label(
        pagina,
        text="Configuración",
        font=("Segoe UI", 18, "bold"),
        bg=C["bg_page"],
        fg=C["text_title"],
    ).pack(anchor="w", pady=(8, 16))

    apariencia = card(pagina, padx=20, pady=16)
    apariencia.pack(fill="x", pady=(0, 14))
    tk.Label(
        apariencia,
        text="Apariencia",
        font=("Segoe UI", 12, "bold"),
        bg=C["bg_card"],
        fg=C["text_title"],
    ).pack(anchor="w")
    tk.Label(
        apariencia,
        text="Elige el tema que se usará al iniciar VACUNOS.",
        font=("Segoe UI", 9),
        bg=C["bg_card"],
        fg=C["text_sub"],
    ).pack(anchor="w", pady=(4, 10))

    preferencias = cargar_preferencias()
    tema_visible = tk.StringVar(
        value="Oscuro" if preferencias["tema"] == "oscuro" else "Claro"
    )
    combo_moderno(apariencia, ("Claro", "Oscuro"), textvariable=tema_visible)

    def guardar():
        tema = "oscuro" if tema_visible.get() == "Oscuro" else "claro"
        try:
            guardar_preferencias(tema)
        except OSError as error:
            messagebox.showerror(
                "No se pudo guardar",
                f"No fue posible guardar la configuración:\n{error}",
                parent=contenedor.winfo_toplevel(),
            )
            return
        messagebox.showinfo(
            "Configuración guardada",
            "El tema elegido se aplicará la próxima vez que abras VACUNOS.",
            parent=contenedor.winfo_toplevel(),
        )

    boton_primario(apariencia, "Guardar configuración", guardar)

    notificaciones = card(pagina, padx=20, pady=16)
    notificaciones.pack(fill="x")
    encabezado = tk.Frame(notificaciones, bg=C["bg_card"])
    encabezado.pack(fill="x")
    tk.Label(
        encabezado,
        text="Notificaciones al celular",
        font=("Segoe UI", 12, "bold"),
        bg=C["bg_card"],
        fg=C["text_title"],
    ).pack(side="left")
    pill_label(encabezado, "No disponible", "amber").pack(side="right")
    tk.Label(
        notificaciones,
        text=(
            "VACUNOS todavía no puede enviar avisos al teléfono. Para habilitarlos "
            "se necesita conectar un servicio de notificaciones y configurar sus "
            "permisos. Por ahora, consulta los avisos disponibles en Resumen General."
        ),
        font=("Segoe UI", 9),
        bg=C["bg_card"],
        fg=C["text_sub"],
        justify="left",
        wraplength=760,
    ).pack(anchor="w", pady=(10, 0))

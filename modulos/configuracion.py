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

from interfaz.estilos import (
    C,
    aplicar_estilo_ttk,
    boton_primario,
    card,
    combo_moderno,
    pill_label,
)


RUTA_CONFIGURACION = (
    Path(os.environ["APPDATA"]) / "VACUNOS" / "configuracion.json"
    if os.environ.get("APPDATA")
    else Path.home() / ".vacunos" / "configuracion.json"
)
PALETA_CLARA = C.copy()
PALETA_OSCURA = {
    **PALETA_CLARA,
    "bg_page": "#171e19",
    "bg_card": "#232e27",
    "bg_input": "#2e3a32",
    "header_dark": "#121b15",
    "header_mid": "#315942",
    "accent": "#a0d8a6",
    "accent_hover": "#b2e3b8",
    "accent_fg": "#142019",
    "border": "#4a5b4e",
    "text_title": "#eaf0ea",
    "text_sub": "#b1bdb3",
    "metric_blue": "#70baf0",
    "metric_purple": "#c3a0f1",
    "metric_teal": "#62d5be",
    "metric_orange": "#ffc078",
    "metric_red": "#ff9292",
    "metric_neutral": "#c4d1c8",
    "pill_green_bg": "#25382b",
    "pill_green_fg": "#b6d8bc",
    "pill_blue_bg": "#25333c",
    "pill_blue_fg": "#b6cad7",
    "pill_amber_bg": "#3a3325",
    "pill_amber_fg": "#e1c98f",
    "pill_red_bg": "#3b2929",
    "pill_red_fg": "#e4b0ae",
    "retiro_bg": "#25382b",
    "retiro_fg": "#b6d8bc",
    "retiro_border": "#506b56",
    "info_bg": "#24313a",
    "info_fg": "#b6cad7",
    "info_border": "#3a4b57",
    "crias_bg": "#382a20",
    "crias_accent": "#e6a15c",
    "crias_header": "#70401f",
    "crias_header_fg": "#fff4e8",
    "sidebar": "#121a15",
    "sidebar_btn": "#202b24",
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
    aplicar_estilo_ttk()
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

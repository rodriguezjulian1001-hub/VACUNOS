import tkinter as tk
from tkinter import ttk

# Paleta, fuentes y componentes visuales compartidos.

C = {
    "bg_page"      : "#f0f4f1",
    "bg_card"      : "#ffffff",
    "bg_input"     : "#f7f9f7",
    "header_dark"  : "#1a3a2a",
    "header_mid"   : "#2d6a4f",
    "accent"       : "#27ae60",
    "accent_hover" : "#1e8449",
    "accent_fg"    : "#ffffff",
    "border"       : "#dde8e1",
    "text_title"   : "#1a2e22",
    "text_sub"     : "#5a7a65",
    "text_white"   : "#ffffff",
    "pill_green_bg": "#eaf7f1",
    "pill_green_fg": "#1a5c3a",
    "pill_blue_bg" : "#e6f1fb",
    "pill_blue_fg" : "#185fa5",
    "pill_amber_bg": "#faeeda",
    "pill_amber_fg": "#854f0b",
    "pill_red_bg"  : "#fcebeb",
    "pill_red_fg"  : "#a32d2d",
    "retiro_bg"    : "#eaf7f1",
    "retiro_fg"    : "#1a5c3a",
    "retiro_border": "#7ec8a0",
    "info_bg"      : "#f0f7ff",
    "info_fg"      : "#185fa5",
    "info_border"  : "#b5d4f4",
    "danger_bg"    : "#fcebeb",
    "danger_fg"    : "#a32d2d",
    "sidebar"      : "#2c3e50",
    "sidebar_btn"  : "#34495e",
}

FONT_TITLE  = ("Segoe UI", 11, "bold")

FONT_LABEL  = ("Segoe UI", 9)

FONT_VALUE  = ("Segoe UI", 10)

FONT_SMALL  = ("Segoe UI", 8)

FONT_HEADER = ("Segoe UI", 16, "bold")

FONT_BTN    = ("Segoe UI", 10, "bold")

def card(parent, **kwargs):
    """Frame con apariencia de tarjeta blanca."""
    defaults = dict(bg=C["bg_card"], highlightbackground=C["border"],
                    highlightthickness=1, relief="flat")
    defaults.update(kwargs)
    return tk.Frame(parent, **defaults)

def seccion_label(parent, texto):
    """Etiqueta de sección en mayúsculas pequeñas."""
    tk.Label(parent, text=texto.upper(), font=("Segoe UI", 8, "bold"),
             bg=C["bg_card"], fg=C["text_sub"]).pack(anchor="w", pady=(10, 3))

def campo_label(parent, texto, bg=None):
    bg = bg or C["bg_card"]
    tk.Label(parent, text=texto, font=FONT_LABEL, bg=bg,
             fg=C["text_sub"]).pack(anchor="w", pady=(8, 2))

def entrada_moderna(parent, **kwargs):
    """Entry con estilo unificado."""
    e = tk.Entry(parent, font=FONT_VALUE, bg=C["bg_input"],
                 fg=C["text_title"], relief="flat",
                 highlightbackground=C["border"], highlightthickness=1,
                 insertbackground=C["accent"], **kwargs)
    e.pack(fill="x", pady=(0, 2), ipady=6)
    return e

def combo_moderno(parent, values, **kwargs):
    """Combobox de solo lectura con tema moderno."""
    style = ttk.Style()
    style.configure("Modern.TCombobox", fieldbackground=C["bg_input"],
                    background=C["bg_input"], foreground=C["text_title"])
    style.map(
        "Modern.TCombobox",
        fieldbackground=[("readonly", C["bg_input"])],
        foreground=[("readonly", C["text_title"])],
        selectbackground=[("readonly", C["bg_input"])],
        selectforeground=[("readonly", C["text_title"])],
    )
    c = ttk.Combobox(parent, values=values, font=FONT_VALUE,
                     state="readonly", style="Modern.TCombobox", **kwargs)
    c.pack(fill="x", pady=(0, 2), ipady=4)
    return c

def texto_moderno(parent, height=4):
    """Área de texto con borde sutil."""
    t = tk.Text(parent, height=height, font=FONT_VALUE,
                bg=C["bg_input"], fg=C["text_title"], relief="flat",
                highlightbackground=C["border"], highlightthickness=1,
                insertbackground=C["accent"], padx=8, pady=6, wrap="word")
    t.pack(fill="x", pady=(0, 2))
    return t

def boton_primario(parent, texto, comando, bg=None, fg=None):
    """Botón verde principal."""
    bg = bg or C["accent"]
    fg = fg if fg is not None else C["accent_fg"]
    btn = tk.Button(parent, text=texto, font=FONT_BTN,
                    bg=bg, fg=fg, relief="flat", cursor="hand2",
                    activebackground=C["accent_hover"], activeforeground=fg,
                    bd=0, command=comando)
    btn.pack(fill="x", pady=(10, 4), ipady=9)
    return btn

def pill_label(parent, texto, tipo="green"):
    """Etiqueta tipo pastilla (pill) con colores semánticos."""
    colores = {
        "green": (C["pill_green_bg"], C["pill_green_fg"]),
        "blue" : (C["pill_blue_bg"],  C["pill_blue_fg"]),
        "amber": (C["pill_amber_bg"], C["pill_amber_fg"]),
        "red"  : (C["pill_red_bg"],   C["pill_red_fg"]),
    }
    bg, fg = colores.get(tipo, colores["green"])
    lbl = tk.Label(parent, text=texto, font=("Segoe UI", 8, "bold"),
                   bg=bg, fg=fg, padx=8, pady=2, relief="flat")
    return lbl

def tipo_a_color(tipo):
    """Devuelve el color de la pill según el tipo de evento."""
    mapa = {
        "Vacuna"              : "green",
        "Desparasitación"     : "blue",
        "Revisión"            : "blue",
        "Laboratorio"         : "blue",
        "Parto"               : "amber",
        "Tratamiento Hormonal": "amber",
        "Enfermedad"          : "red",
        "Cirugía"             : "red",
        "Fallecido"           : "red",
        "Otro"                : "green",
    }
    return mapa.get(tipo, "green")

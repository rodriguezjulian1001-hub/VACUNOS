"""
Define la paleta de colores activa, tipografías y constructores de widgets
estandarizados (tarjetas, entradas, combos, botones y etiquetas tipo pill).
"""

import tkinter as tk
from tkinter import ttk

# Diccionario de colores activo de la aplicación (se actualiza al aplicar un tema)
C = {
    "bg_page": "#f0f4f1",
    "bg_card": "#ffffff",
    "bg_input": "#f7f9f7",
    "header_dark": "#1a3a2a",
    "header_mid": "#2d6a4f",
    "accent": "#27ae60",
    "accent_hover": "#1e8449",
    "accent_fg": "#ffffff",
    "border": "#dde8e1",
    "text_title": "#1a2e22",
    "text_sub": "#5a7a65",
    "text_white": "#ffffff",
    "pill_green_bg": "#eaf7f1",
    "pill_green_fg": "#1a5c3a",
    "pill_blue_bg": "#e6f1fb",
    "pill_blue_fg": "#185fa5",
    "pill_amber_bg": "#faeeda",
    "pill_amber_fg": "#854f0b",
    "pill_red_bg": "#fcebeb",
    "pill_red_fg": "#a32d2d",
    "retiro_bg": "#eaf7f1",
    "retiro_fg": "#1a5c3a",
    "retiro_border": "#7ec8a0",
    "info_bg": "#f0f7ff",
    "info_fg": "#185fa5",
    "info_border": "#b5d4f4",
    "danger_bg": "#fcebeb",
    "danger_fg": "#a32d2d",
    "metric_blue": "#2980b9",
    "metric_purple": "#8e44ad",
    "metric_teal": "#16a085",
    "metric_orange": "#d35400",
    "metric_red": "#c0392b",
    "metric_neutral": "#7f8c8d",
    "crias_bg": "#fff2e5",
    "crias_accent": "#c45b1a",
    "crias_header": "#8f4315",
    "crias_header_fg": "#ffffff",
    "sidebar": "#2c3e50",
    "sidebar_btn": "#34495e",
    "sidebar_btn_active": "#27ae60",
    "sidebar_btn_active_fg": "#ffffff",
}

# Fuentes tipográficas compartidas entre vistas y componentes
FONT_TITLE = ("Segoe UI", 11, "bold")
FONT_LABEL = ("Segoe UI", 9)
FONT_VALUE = ("Segoe UI", 10)
FONT_SMALL = ("Segoe UI", 8)
FONT_HEADER = ("Segoe UI", 16, "bold")
FONT_BTN = ("Segoe UI", 10, "bold")


# Función para crear un contenedor tipo tarjeta con borde sutil
def card(parent, **kwargs):
    """Frame con apariencia de tarjeta."""
    defaults = dict(
        bg=C["bg_card"],
        highlightbackground=C["border"],
        highlightthickness=1,
        relief="flat",
    )
    defaults.update(kwargs)
    return tk.Frame(parent, **defaults)


# Función para crear un título de sección en mayúsculas pequeñas
def seccion_label(parent, texto):
    """Etiqueta de sección en mayúsculas pequeñas."""
    tk.Label(
        parent,
        text=texto.upper(),
        font=("Segoe UI", 8, "bold"),
        bg=C["bg_card"],
        fg=C["text_sub"],
    ).pack(anchor="w", pady=(10, 3))


# Función para crear la etiqueta descriptiva de un campo de formulario
def campo_label(parent, texto, bg=None):
    """Etiqueta descriptiva para un campo de formulario."""
    bg = bg or C["bg_card"]
    tk.Label(
        parent,
        text=texto,
        font=FONT_LABEL,
        bg=bg,
        fg=C["text_sub"],
    ).pack(anchor="w", pady=(8, 2))


# Función para crear un campo de texto de una línea con estilo uniforme
def entrada_moderna(parent, **kwargs):
    """Entry con estilo unificado."""
    e = tk.Entry(
        parent,
        font=FONT_VALUE,
        bg=C["bg_input"],
        fg=C["text_title"],
        relief="flat",
        highlightbackground=C["border"],
        highlightthickness=1,
        insertbackground=C["accent"],
        **kwargs,
    )
    e.pack(fill="x", pady=(0, 2), ipady=6)
    return e


# Función para crear un desplegable de solo lectura estilizado
def combo_moderno(parent, values, **kwargs):
    """Combobox de solo lectura con tema moderno."""
    style = ttk.Style()
    style.configure(
        "Modern.TCombobox",
        fieldbackground=C["bg_input"],
        background=C["bg_input"],
        foreground=C["text_title"],
    )
    style.map(
        "Modern.TCombobox",
        fieldbackground=[("readonly", C["bg_input"])],
        foreground=[("readonly", C["text_title"])],
        selectbackground=[("readonly", C["bg_input"])],
        selectforeground=[("readonly", C["text_title"])],
    )
    c = ttk.Combobox(
        parent,
        values=values,
        font=FONT_VALUE,
        state="readonly",
        style="Modern.TCombobox",
        **kwargs,
    )
    c.pack(fill="x", pady=(0, 2), ipady=4)
    return c


# Función para crear un área de texto multilínea con ajuste de palabra
def texto_moderno(parent, height=4):
    """Área de texto con borde sutil."""
    t = tk.Text(
        parent,
        height=height,
        font=FONT_VALUE,
        bg=C["bg_input"],
        fg=C["text_title"],
        relief="flat",
        highlightbackground=C["border"],
        highlightthickness=1,
        insertbackground=C["accent"],
        padx=8,
        pady=6,
        wrap="word",
    )
    t.pack(fill="x", pady=(0, 2))
    return t


# Función para crear el botón principal de acción
def boton_primario(parent, texto, comando, bg=None, fg=None):
    """Botón principal de acción."""
    bg = bg or C["accent"]
    fg = fg if fg is not None else C["accent_fg"]
    btn = tk.Button(
        parent,
        text=texto,
        font=FONT_BTN,
        bg=bg,
        fg=fg,
        relief="flat",
        cursor="hand2",
        activebackground=C["accent_hover"],
        activeforeground=fg,
        bd=0,
        command=comando,
    )
    btn.pack(fill="x", pady=(10, 4), ipady=9)
    return btn


# Función para crear una etiqueta corta tipo pastilla según estado o categoría
def pill_label(parent, texto, tipo="green"):
    """Etiqueta tipo pastilla (pill) con colores semánticos."""
    colores = {
        "green": (C["pill_green_bg"], C["pill_green_fg"]),
        "blue": (C["pill_blue_bg"], C["pill_blue_fg"]),
        "amber": (C["pill_amber_bg"], C["pill_amber_fg"]),
        "red": (C["pill_red_bg"], C["pill_red_fg"]),
    }
    bg, fg = colores.get(tipo, colores["green"])
    return tk.Label(
        parent,
        text=texto,
        font=("Segoe UI", 8, "bold"),
        bg=bg,
        fg=fg,
        padx=8,
        pady=2,
        relief="flat",
    )


# Función para asignar el color de pastilla correspondiente a cada tipo de evento
def tipo_a_color(tipo):
    """Devuelve el color de la pill según el tipo de evento."""
    mapa = {
        "Vacuna": "green",
        "Desparasitación": "blue",
        "Revisión": "blue",
        "Laboratorio": "blue",
        "Parto": "amber",
        "Tratamiento Hormonal": "amber",
        "Enfermedad": "red",
        "Cirugía": "red",
        "Fallecido": "red",
        "Otro": "green",
    }
    return mapa.get(tipo, "green")


# Función para sincronizar los widgets ttk (tablas y combos) con el diccionario C
def aplicar_estilo_ttk():
    """Sincroniza los estilos de ttk (Treeview y Combobox) con la paleta C."""
    style = ttk.Style()
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    # Configura filas y selección de las tablas Treeview
    style.configure(
        "Treeview",
        background=C["bg_page"],
        fieldbackground=C["bg_page"],
        foreground=C["text_title"],
        bordercolor=C["border"],
        rowheight=28,
        font=FONT_VALUE,
    )
    style.map(
        "Treeview",
        background=[("selected", C["header_mid"])],
        foreground=[("selected", C["text_white"])],
    )

    # Configura encabezados de columna en las tablas Treeview
    style.configure(
        "Treeview.Heading",
        background=C["header_dark"],
        foreground=C["text_white"],
        bordercolor=C["border"],
        font=("Segoe UI", 9, "bold"),
        padding=(8, 6),
    )
    style.map(
        "Treeview.Heading",
        background=[("active", C["header_mid"])],
    )

    # Configura el desplegable personalizado para estados normal y de solo lectura
    style.configure(
        "Modern.TCombobox",
        fieldbackground=C["bg_input"],
        background=C["bg_input"],
        foreground=C["text_title"],
        arrowcolor=C["text_title"],
        bordercolor=C["border"],
    )
    style.map(
        "Modern.TCombobox",
        fieldbackground=[("readonly", C["bg_input"])],
        foreground=[("readonly", C["text_title"])],
        selectbackground=[("readonly", C["bg_input"])],
        selectforeground=[("readonly", C["text_title"])],
    )
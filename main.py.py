import basededatos
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from datetime import datetime
import os

C = {
    "bg_page"      : "#f0f4f1",
    "bg_card"      : "#ffffff",
    "bg_input"     : "#f7f9f7",
    "header_dark"  : "#1a3a2a",
    "header_mid"   : "#2d6a4f",
    "accent"       : "#27ae60",
    "accent_hover" : "#1e8449",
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

# ══════════════════════════════════════════════════════════
#  HELPERS DE UI – componentes reutilizables
# ══════════════════════════════════════════════════════════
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
    fg = fg or C["text_white"]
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

# ══════════════════════════════════════════════════════════
#  FORMULARIO REGISTRO NUEVO ANIMAL
# ══════════════════════════════════════════════════════════
def abrir_formulario(tabla_principal):
    ventana_registro = tk.Toplevel()
    ventana_registro.title("Registrar Animal — VACUNOS")
    ventana_registro.geometry("520x700")
    ventana_registro.configure(bg=C["bg_page"])
    ventana_registro.resizable(False, False)

    # Estilo de encabezado.
    hdr = tk.Frame(ventana_registro, bg=C["header_dark"])
    hdr.pack(fill="x")
    hdr_inner = tk.Frame(hdr, bg=C["header_dark"], pady=18)
    hdr_inner.pack(fill="x", padx=24)
    ico = tk.Canvas(hdr_inner, width=40, height=40, bg=C["header_dark"], highlightthickness=0)
    ico.pack(side="left")
    ico.create_oval(2, 2, 38, 38, fill=C["header_mid"], outline="")
    ico.create_text(21, 21, text="🐄", font=("Segoe UI", 16))
    hdr_txt = tk.Frame(hdr_inner, bg=C["header_dark"])
    hdr_txt.pack(side="left", padx=12)
    tk.Label(hdr_txt, text="Registrar Nuevo Animal",
             font=("Segoe UI", 13, "bold"), bg=C["header_dark"], fg="white").pack(anchor="w")
    tk.Label(hdr_txt, text="Completa todos los campos obligatorios (*)",
             font=("Segoe UI", 9), bg=C["header_dark"], fg="#7ec8a0").pack(anchor="w")
    # Línea de color verde divisoria.
    tk.Frame(ventana_registro, bg=C["accent"], height=3).pack(fill="x")

    body = tk.Frame(ventana_registro, bg=C["bg_page"], padx=30, pady=16)
    body.pack(fill="both", expand=True)

    RAZAS = sorted([
        "Angus", "Ayrshire", "Blanco Orejinegro", "Brahman", "Cebú",
        "Charolais", "Criollo", "Guernsey", "Gyr", "Hereford",
        "Holstein", "Jersey", "Limousin", "Mestizo", "Nelore",
        "Normando", "Otra", "Pardo Suizo", "Romosinuano", "Sanmartinero",
        "Simmental"
    ])

    ESTADOS_HEMBRA = sorted(["Saludable", "Gestación", "Tratamiento", "Crítico"])
    ESTADOS_MACHO  = sorted(["Saludable", "Tratamiento", "Crítico"])

    def seccion(texto):
        """Crea un separador visual con barra verde."""
        f = tk.Frame(body, bg=C["bg_page"])
        f.pack(fill="x", pady=(14, 4))
        tk.Frame(f, bg=C["accent"], width=3, height=16).pack(side="left")
        tk.Label(f, text=texto, font=("Segoe UI", 9, "bold"),
                 bg=C["bg_page"], fg=C["text_sub"], padx=6).pack(side="left")

    def campo(label, placeholder=""):
        """Entry con placeholder que desaparece al hacer foco."""
        tk.Label(body, text=label, font=FONT_LABEL,
                 bg=C["bg_page"], fg=C["text_sub"]).pack(anchor="w", pady=(6, 2))
        e = tk.Entry(body, font=FONT_VALUE, bg=C["bg_input"], fg=C["text_title"],
                     relief="flat", highlightbackground=C["border"],
                     highlightthickness=1, insertbackground=C["accent"])
        e.pack(fill="x", ipady=7)
        if placeholder:
            e.insert(0, placeholder)
            e.config(fg=C["text_sub"])
            def on_focus_in(ev, widget=e, ph=placeholder):
                if widget.get() == ph:
                    widget.delete(0, tk.END)
                    widget.config(fg=C["text_title"])
            def on_focus_out(ev, widget=e, ph=placeholder):
                if not widget.get():
                    widget.insert(0, ph)
                    widget.config(fg=C["text_sub"])
            e.bind("<FocusIn>", on_focus_in)
            e.bind("<FocusOut>", on_focus_out)
        return e

    # --- Sección Identificación ---
    seccion("Identificación")
    ent_arete = campo("Número de Arete *", "Ej: MX-001")
    ent_arete.config(validate="key", validatecommand=(ventana_registro.register(lambda s: len(s) <= 15), "%P"))

    tk.Label(body, text="Raza *", font=FONT_LABEL, bg=C["bg_page"], fg=C["text_sub"]).pack(anchor="w", pady=(6, 2))
    combo_raza = ttk.Combobox(body, values=RAZAS, font=FONT_VALUE, state="readonly")
    combo_raza.pack(fill="x", ipady=5)
    combo_raza.set("Seleccione una raza")

    # --- Características ---
    seccion("Características")
    row_sex_est = tk.Frame(body, bg=C["bg_page"])
    row_sex_est.pack(fill="x", pady=(4, 0))
    row_sex_est.columnconfigure(0, weight=1)
    row_sex_est.columnconfigure(1, weight=1)

    lf_sexo = tk.Frame(row_sex_est, bg=C["bg_page"])
    lf_sexo.grid(row=0, column=0, sticky="ew", padx=(0, 6))
    tk.Label(lf_sexo, text="Sexo *", font=FONT_LABEL, bg=C["bg_page"], fg=C["text_sub"]).pack(anchor="w", pady=(0, 2))
    combo_sexo = ttk.Combobox(lf_sexo, values=["Hembra", "Macho"], state="readonly", font=FONT_VALUE)
    combo_sexo.pack(fill="x", ipady=5)
    combo_sexo.set("Seleccione sexo")

    lf_est = tk.Frame(row_sex_est, bg=C["bg_page"])
    lf_est.grid(row=0, column=1, sticky="ew", padx=(6, 0))
    tk.Label(lf_est, text="Estado Actual *", font=FONT_LABEL, bg=C["bg_page"], fg=C["text_sub"]).pack(anchor="w", pady=(0, 2))
    combo_estado = ttk.Combobox(lf_est, values=ESTADOS_HEMBRA, state="readonly", font=FONT_VALUE)
    combo_estado.pack(fill="x", ipady=5)
    combo_estado.set("Seleccione estado")

    def actualizar_estados(*args):
        """Oculta 'Gestación' si el sexo es Macho."""
        sexo = combo_sexo.get()
        if sexo == "Macho":
            combo_estado['values'] = ESTADOS_MACHO
            if combo_estado.get() == "Gestación":
                combo_estado.set("Seleccione estado")
        else:
            combo_estado['values'] = ESTADOS_HEMBRA
    combo_sexo.bind("<<ComboboxSelected>>", actualizar_estados)

    # --- Datos adicionales ---
    seccion("Datos adicionales")
    row_crias_peso = tk.Frame(body, bg=C["bg_page"])
    row_crias_peso.pack(fill="x", pady=(4, 0))
    row_crias_peso.columnconfigure(0, weight=1)
    row_crias_peso.columnconfigure(1, weight=1)

    lf_crias = tk.Frame(row_crias_peso, bg=C["bg_page"])
    lf_crias.grid(row=0, column=0, sticky="ew", padx=(0, 6))
    tk.Label(lf_crias, text="Número de Crías", font=FONT_LABEL, bg=C["bg_page"], fg=C["text_sub"]).pack(anchor="w", pady=(0, 2))
    ent_crias = tk.Entry(lf_crias, font=FONT_VALUE, bg=C["bg_input"], fg=C["text_title"],
                         relief="flat", highlightbackground=C["border"], highlightthickness=1,
                         insertbackground=C["accent"])
    ent_crias.pack(fill="x", ipady=7)
    ent_crias.insert(0, "0")

    lf_peso = tk.Frame(row_crias_peso, bg=C["bg_page"])
    lf_peso.grid(row=0, column=1, sticky="ew", padx=(6, 0))
    tk.Label(lf_peso, text="Peso (kg) *", font=FONT_LABEL, bg=C["bg_page"], fg=C["text_sub"]).pack(anchor="w", pady=(0, 2))
    ent_peso = tk.Entry(lf_peso, font=FONT_VALUE, bg=C["bg_input"], fg=C["text_title"],
                        relief="flat", highlightbackground=C["border"], highlightthickness=1,
                        insertbackground=C["accent"])
    ent_peso.pack(fill="x", ipady=7)
    ent_peso.insert(0, "")

    # Notas opcionales
    tk.Label(body, text="Notas adicionales (opcional)", font=FONT_LABEL,
             bg=C["bg_page"], fg=C["text_sub"]).pack(anchor="w", pady=(10, 2))
    txt_notas = tk.Text(body, height=3, font=FONT_VALUE, bg=C["bg_input"],
                        fg=C["text_title"], relief="flat",
                        highlightbackground=C["border"], highlightthickness=1,
                        insertbackground=C["accent"], padx=8, pady=6)
    txt_notas.pack(fill="x")

    # --- Lógica de guardado ---
    def _guardar():
        arete_val = ent_arete.get().strip()
        # Validar que el arete no esté vacío y no sea el placeholder
        if not arete_val or arete_val == "Ej: MX-001":
            messagebox.showwarning("Atención", "El número de Arete es obligatorio.")
            return
        raza_val = combo_raza.get()
        if raza_val == "Seleccione una raza":
            messagebox.showwarning("Atención", "Debe seleccionar una raza.")
            return
        sexo_val = combo_sexo.get()
        if sexo_val == "Seleccione sexo":
            messagebox.showwarning("Atención", "Debe seleccionar el sexo.")
            return
        estado_val = combo_estado.get()
        if estado_val == "Seleccione estado":
            messagebox.showwarning("Atención", "Debe seleccionar un estado.")
            return
        crias_str = ent_crias.get().strip()
        if not crias_str.isdigit():
            messagebox.showwarning("Atención", "Número de crías debe ser un valor entero.")
            return
        crias_val = int(crias_str)
        peso_str = ent_peso.get().strip()
        if not peso_str:
            messagebox.showwarning("Atención", "El peso es obligatorio.")
            return
        try:
            peso_val = float(peso_str)
            if peso_val <= 0:
                raise ValueError
        except:
            messagebox.showwarning("Atención", "Peso debe ser un número positivo (ej: 450.5).")
            return

        # Evitar aretes duplicados consultando la BD
        try:
            conn_check = basededatos.obtener_conexion()
            cur_check = conn_check.cursor()
            cur_check.execute("SELECT id FROM animales WHERE arete = ?", (arete_val,))
            if cur_check.fetchone():
                messagebox.showwarning("Atención", f"El arete '{arete_val}' ya está registrado.\nIngrese un número diferente.")
                conn_check.close()
                return
            conn_check.close()
        except Exception as e:
            messagebox.showerror("Error", f"Error al verificar arete: {e}")
            return

        # Insertar nuevo animal
        try:
            conexion = basededatos.obtener_conexion()
            cursor = conexion.cursor()
            sql = ("INSERT INTO animales (arete, raza, sexo, estado, crias, peso, fecha_ingreso) "
                   "VALUES (?, ?, ?, ?, ?, ?, ?)")
            datos = (arete_val, raza_val, sexo_val, estado_val, crias_val, peso_val,
                     datetime.now().strftime("%Y-%m-%d"))
            cursor.execute(sql, datos)
            conexion.commit()
            conexion.close()
            messagebox.showinfo("Éxito", f"Animal {arete_val} registrado correctamente.")
            ventana_registro.destroy()
            # Refrescar la tabla de inventario
            if tabla_principal and hasattr(tabla_principal, 'cargar_datos'):
                tabla_principal.cargar_datos()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {e}")

    btn_frame = tk.Frame(ventana_registro, bg=C["bg_page"], padx=30, pady=16)
    btn_frame.pack(fill="x")
    tk.Button(btn_frame, text="💾   GUARDAR ANIMAL", font=FONT_BTN,
              bg=C["accent"], fg="white", relief="flat", cursor="hand2",
              activebackground=C["accent_hover"],
              command=_guardar).pack(fill="x", ipady=11)

# ══════════════════════════════════════════════════════════
#  PANEL — RESUMEN GENERAL
# ══════════════════════════════════════════════════════════
def mostrar_resumen(contenedor):
    for widget in contenedor.winfo_children():
        widget.destroy()

    # Canvas con scrollbar
    cv = tk.Canvas(contenedor, bg=C["bg_page"], highlightthickness=0, bd=0)
    sb = ttk.Scrollbar(contenedor, orient="vertical", command=cv.yview)
    cv.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y")
    cv.pack(side="left", fill="both", expand=True)

    sf = tk.Frame(cv, bg=C["bg_page"])
    win = cv.create_window((0, 0), window=sf, anchor="nw")
    cv.bind("<Configure>", lambda e: cv.itemconfig(win, width=e.width))
    sf.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))

    # Manejo de scroll con rueda del mouse (Windows y Linux)
    def _scroll(event):
        try:
            if cv.winfo_exists():
                if event.delta:
                    cv.yview_scroll(int(-1 * event.delta / 120), "units")
                elif event.num == 4:
                    cv.yview_scroll(-1, "units")
                elif event.num == 5:
                    cv.yview_scroll(1, "units")
        except tk.TclError:
            pass

    cv.bind("<MouseWheel>", _scroll)
    cv.bind("<Button-4>", _scroll)
    cv.bind("<Button-5>", _scroll)
    cv.bind("<Enter>", lambda e: cv.focus_set())
    ventana_principal = contenedor.winfo_toplevel()
    ventana_principal.unbind("<MouseWheel>")
    ventana_principal.unbind("<Button-4>")
    ventana_principal.unbind("<Button-5>")
    ventana_principal.bind("<MouseWheel>", _scroll)
    ventana_principal.bind("<Button-4>", _scroll)
    ventana_principal.bind("<Button-5>", _scroll)
    def _on_destroy(event):
        ventana_principal.unbind("<MouseWheel>")
        ventana_principal.unbind("<Button-4>")
        ventana_principal.unbind("<Button-5>")
    contenedor.bind("<Destroy>", _on_destroy)

    # Título y fecha
    tit = tk.Frame(sf, bg=C["bg_page"])
    tit.pack(fill="x", padx=20, pady=(18, 6))
    tk.Label(tit, text="Panel de Control", font=("Segoe UI", 22, "bold"),
             bg=C["bg_page"], fg=C["text_title"]).pack(side="left")
    fecha_hoy = datetime.now().strftime("%d de %B, %Y")
    tk.Label(tit, text=fecha_hoy, font=("Segoe UI", 11), bg=C["bg_page"], fg=C["text_sub"]).pack(side="right", pady=(6, 0))
    tk.Frame(sf, bg=C["border"], height=1).pack(fill="x", padx=20, pady=(0, 12))

    # Obtiene todas las métricas del hato desde la BD
    def obtener_datos():
        total = basededatos.contar_total_animales() or 0
        gestacion = basededatos.contar_por_estado("Gestación") or 0
        saludables = basededatos.contar_por_estado("Saludable") or 0
        criticos = basededatos.contar_por_estado("Crítico") or 0
        tratamiento = basededatos.contar_por_estado("Tratamiento") or 0
        prod_hoy = basededatos.obtener_produccion_hoy() or 0
        hembras_c, total_crias = basededatos.contar_hembras_con_crias()
        machos = basededatos.contar_por_estado_sexo("Macho") or 0
        hembras = basededatos.contar_por_estado_sexo("Hembra") or 0
        return {
            "total": total, "gestacion": gestacion, "saludables": saludables,
            "criticos": criticos, "tratamiento": tratamiento, "prod_hoy": prod_hoy,
            "hembras_c": hembras_c, "total_crias": total_crias,
            "machos": machos, "hembras": hembras,
        }

    datos = obtener_datos()
    tarjetas_valores = {}

    # Crea las tarjetas métricas con borde izquierdo de color
    def crear_tarjeta(parent, titulo, valor_inicial, subtitulo, color, emoji):
        card = tk.Frame(parent, bg=C["bg_card"], highlightbackground=C["border"],
                        highlightthickness=1, bd=0)
        card.pack(side="left", fill="both", expand=True, padx=6, pady=4)
        border = tk.Frame(card, bg=color, width=6)
        border.pack(side="left", fill="y")
        inner = tk.Frame(card, bg=C["bg_card"], padx=16, pady=14)
        inner.pack(side="left", fill="both", expand=True)
        top = tk.Frame(inner, bg=C["bg_card"])
        top.pack(fill="x")
        tk.Label(top, text=emoji, font=("Segoe UI", 18), bg=C["bg_card"]).pack(side="right")
        tk.Label(top, text=titulo, font=("Segoe UI", 9), bg=C["bg_card"], fg=C["text_sub"]).pack(anchor="w")
        valor_label = tk.Label(inner, text=str(valor_inicial), font=("Segoe UI", 28, "bold"),
                               bg=C["bg_card"], fg=color)
        valor_label.pack(anchor="w", pady=(6, 2))
        tk.Label(inner, text=subtitulo, font=("Segoe UI", 8), bg=C["bg_card"], fg=C["text_sub"]).pack(anchor="w")
        return valor_label

    # Primera fila de tarjetas
    tarjetas_frame = tk.Frame(sf, bg=C["bg_page"])
    tarjetas_frame.pack(fill="x", padx=20, pady=10)
    row1 = tk.Frame(tarjetas_frame, bg=C["bg_page"])
    row1.pack(fill="x", pady=2)
    tarjetas_valores["total"] = crear_tarjeta(row1, "Total Animales", datos["total"], "en el hato", "#2980b9", "🐄")
    tarjetas_valores["gestacion"] = crear_tarjeta(row1, "En Gestación", datos["gestacion"], "hembras preñadas", "#8e44ad", "🐮")
    tarjetas_valores["saludables"] = crear_tarjeta(row1, "Saludables", datos["saludables"], "sin problemas", C["accent"], "✅")
    tarjetas_valores["alertas"] = crear_tarjeta(row1, "Alertas Activas", datos["criticos"]+datos["tratamiento"], "crítico + tratamiento", C["danger_fg"], "⚠️")

    # Segunda fila de tarjetas
    row2 = tk.Frame(tarjetas_frame, bg=C["bg_page"])
    row2.pack(fill="x", pady=2)
    tarjetas_valores["prod_hoy"] = crear_tarjeta(row2, "Producción Hoy", f"{datos['prod_hoy']:.1f} L", "litros registrados hoy", "#16a085", "🥛")
    tarjetas_valores["hembras_c"] = crear_tarjeta(row2, "Hembras con Crías", datos["hembras_c"], f"{datos['total_crias']} crías en total", "#d35400", "🐄")
    tarjetas_valores["tratamiento"] = crear_tarjeta(row2, "En Tratamiento", datos["tratamiento"], "bajo atención médica", "#c0392b", "💊")
    tarjetas_valores["machos_hembras"] = crear_tarjeta(row2, "Machos / Hembras", f"{datos['machos']}/{datos['hembras']}", "distribución del hato", "#7f8c8d", "⚖️")

    # --- Sección: Registro de producción por animal ---
    prod_frame = tk.Frame(sf, bg=C["bg_card"], highlightbackground=C["border"], highlightthickness=1, bd=0)
    prod_frame.pack(fill="x", padx=20, pady=10)
    prod_inner = tk.Frame(prod_frame, bg=C["bg_card"], padx=20, pady=16)
    prod_inner.pack(fill="x")
    tk.Label(prod_inner, text="🥛  REGISTRO DE PRODUCCIÓN POR ANIMAL",
             font=("Segoe UI", 12, "bold"), bg=C["bg_card"], fg=C["text_title"]).pack(anchor="w", pady=(0,12))

    hembras = basededatos.obtener_hembras()
    if not hembras:
        hembras = [("No hay hembras", 0)]
    sel_frame = tk.Frame(prod_inner, bg=C["bg_card"])
    sel_frame.pack(fill="x", pady=5)
    tk.Label(sel_frame, text="Animal:", font=("Segoe UI", 10), bg=C["bg_card"], fg=C["text_sub"]).pack(side="left")
    combo_animal = ttk.Combobox(sel_frame, values=[f"{a[1]} (ID:{a[0]})" for a in hembras],
                                 font=("Segoe UI", 10), state="readonly", width=25)
    combo_animal.pack(side="left", padx=10)
    if hembras and hembras[0][0] != 0:
        combo_animal.current(0)

    entry_frame = tk.Frame(prod_inner, bg=C["bg_card"])
    entry_frame.pack(fill="x", pady=8)
    tk.Label(entry_frame, text="Litros *:", font=("Segoe UI", 10), bg=C["bg_card"], fg=C["text_sub"]).pack(side="left")
    ent_litros = tk.Entry(entry_frame, font=("Segoe UI", 12), width=8, bg=C["bg_input"],
                          relief="flat", highlightbackground=C["border"], highlightthickness=1)
    ent_litros.pack(side="left", padx=10, ipady=5)
    tk.Label(entry_frame, text="Notas:", font=("Segoe UI", 10), bg=C["bg_card"], fg=C["text_sub"]).pack(side="left", padx=(20,0))
    ent_notas = tk.Entry(entry_frame, font=("Segoe UI", 11), bg=C["bg_input"],
                         relief="flat", highlightbackground=C["border"], highlightthickness=1)
    ent_notas.pack(side="left", padx=10, fill="x", expand=True, ipady=5)

    btn_guardar = tk.Button(prod_inner, text="💾  Registrar Producción", font=("Segoe UI", 10, "bold"),
                            bg=C["accent"], fg="white", relief="flat", cursor="hand2",
                            activebackground=C["accent_hover"], bd=0)
    btn_guardar.pack(pady=10, ipady=6, padx=20)

    # Tabla de últimos registros de producción
    tabla_frame = tk.Frame(prod_inner, bg=C["bg_card"])
    tabla_frame.pack(fill="x", pady=(10,0))
    tk.Label(tabla_frame, text="📋  ÚLTIMOS REGISTROS",
             font=("Segoe UI", 10, "bold"), bg=C["bg_card"], fg=C["text_sub"]).pack(anchor="w", pady=(0,6))
    columnas = ("Arete", "Fecha", "Litros", "Notas")
    tabla_registros = ttk.Treeview(tabla_frame, columns=columnas, show="headings", height=5)
    style = ttk.Style()
    style.configure("Treeview", font=("Segoe UI", 9), rowheight=25)
    style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
    for col in columnas:
        tabla_registros.heading(col, text=col)
        tabla_registros.column(col, width=100 if col != "Notas" else 200, anchor="center")
    tabla_registros.pack(fill="x")

    btn_eliminar = tk.Button(tabla_frame, text="🗑️  Eliminar registro seleccionado",
                             font=("Segoe UI", 9), bg="#e74c3c", fg="white", relief="flat", cursor="hand2",
                             activebackground="#c0392b", bd=0)
    btn_eliminar.pack(pady=(6,0), ipady=4, padx=10)

    # --- Alertas veterinarias ---
    alert_frame = tk.Frame(sf, bg=C["bg_card"], highlightbackground=C["danger_fg"], highlightthickness=1, bd=0)
    alert_frame.pack(fill="x", padx=20, pady=10)
    tk.Label(alert_frame, text="⚠️   ALERTAS DE ATENCIÓN VETERINARIA",
             font=("Segoe UI", 11, "bold"), bg=C["danger_fg"], fg="white", pady=10).pack(fill="x")
    alertas_container = tk.Frame(alert_frame, bg=C["bg_card"])
    alertas_container.pack(fill="x", padx=10, pady=6)

    # --- Hembras con crías ---
    crias_frame = tk.Frame(sf, bg=C["bg_card"], highlightbackground="#d35400", highlightthickness=1, bd=0)
    crias_frame.pack(fill="x", padx=20, pady=10)
    tk.Label(crias_frame, text="🐮   HEMBRAS CON CRÍAS",
             font=("Segoe UI", 11, "bold"), bg="#d35400", fg="white", pady=10).pack(fill="x")
    crias_container = tk.Frame(crias_frame, bg=C["bg_card"])
    crias_container.pack(fill="x", padx=10, pady=6)

    # --- Funciones de actualización dinámica ---
    def refrescar_tarjetas():
        d = obtener_datos()
        tarjetas_valores["total"].config(text=str(d["total"]))
        tarjetas_valores["gestacion"].config(text=str(d["gestacion"]))
        tarjetas_valores["saludables"].config(text=str(d["saludables"]))
        tarjetas_valores["alertas"].config(text=str(d["criticos"]+d["tratamiento"]))
        tarjetas_valores["prod_hoy"].config(text=f"{d['prod_hoy']:.1f} L")
        tarjetas_valores["hembras_c"].config(text=str(d["hembras_c"]))
        tarjetas_valores["tratamiento"].config(text=str(d["tratamiento"]))
        tarjetas_valores["machos_hembras"].config(text=f"{d['machos']}/{d['hembras']}")

    def cargar_ultimos_registros():
        for item in tabla_registros.get_children():
            tabla_registros.delete(item)
        registros = basededatos.obtener_ultimos_registros_produccion(10)
        for reg in registros:
            arete, fecha, litros, notas, id_reg = reg
            tabla_registros.insert("", "end", values=(arete, fecha, litros, notas), iid=str(id_reg))

    def cargar_alertas():
        for w in alertas_container.winfo_children():
            w.destroy()
        animales = basededatos.obtener_criticos_y_tratamiento()
        if not animales:
            tk.Label(alertas_container, text="✅  Todo el hato está en buen estado.",
                     font=FONT_VALUE, bg=C["bg_card"], fg=C["accent"], pady=8).pack()
        else:
            for a in animales:
                arete, raza, estado, sexo, crias = a
                color_pill = C["danger_fg"] if estado in ("Crítico","Critico") else "#c0392b"
                bg_row = "#fff5f5" if estado in ("Crítico","Critico") else "#fff8f0"
                r = tk.Frame(alertas_container, bg=bg_row, highlightbackground=C["border"], highlightthickness=1)
                r.pack(fill="x", pady=3)
                inner_r = tk.Frame(r, bg=bg_row, padx=12, pady=6)
                inner_r.pack(fill="x")
                tk.Label(inner_r, text=f"🐄  Arete: {arete}  ({raza})  · {sexo}",
                         font=("Segoe UI", 10, "bold"), bg=bg_row, fg=C["text_title"]).pack(side="left")
                tk.Label(inner_r, text=estado, font=("Segoe UI", 9, "bold"),
                         bg=color_pill, fg="white", padx=8, pady=2).pack(side="right")

    def cargar_hembras_crias():
        for w in crias_container.winfo_children():
            w.destroy()
        hembras_lista = basededatos.obtener_hembras_con_crias()
        if not hembras_lista:
            tk.Label(crias_container, text="Sin hembras con crías registradas.",
                     font=FONT_VALUE, bg=C["bg_card"], fg=C["text_sub"], pady=8).pack()
        else:
            hdr = tk.Frame(crias_container, bg=C["bg_page"])
            hdr.pack(fill="x", pady=(0,4))
            for col, w in [("Arete", 12), ("Raza", 16), ("Crías", 8), ("Estado", 12)]:
                tk.Label(hdr, text=col.upper(), font=("Segoe UI", 8, "bold"),
                         bg=C["bg_page"], fg=C["text_sub"], width=w, anchor="w").pack(side="left")
            for a in hembras_lista:
                arete, raza, n_crias, estado = a
                r = tk.Frame(crias_container, bg=C["bg_input"], highlightbackground=C["border"], highlightthickness=1)
                r.pack(fill="x", pady=2)
                inner_r = tk.Frame(r, bg=C["bg_input"], padx=12, pady=6)
                inner_r.pack(fill="x")
                for val, width in [(arete, 12), (raza or "—", 16), (str(n_crias), 8), (estado, 12)]:
                    tk.Label(inner_r, text=val, font=FONT_VALUE, width=width,
                             bg=C["bg_input"], fg=C["text_title"], anchor="w").pack(side="left")

    def guardar_produccion():
        sel = combo_animal.get()
        if not sel or "(ID:" not in sel:
            messagebox.showwarning("Atención", "Seleccione un animal válido.")
            return
        id_animal = int(sel.split("(ID:")[1].rstrip(")"))
        litros_str = ent_litros.get().strip()
        if not litros_str:
            messagebox.showwarning("Atención", "Ingrese la cantidad de litros.")
            return
        try:
            litros = float(litros_str)
            if litros <= 0:
                raise ValueError
        except:
            messagebox.showwarning("Atención", "Litros debe ser un número positivo.")
            return
        notas = ent_notas.get().strip()
        if basededatos.registrar_produccion_animal(id_animal, litros, notas):
            messagebox.showinfo("Éxito", "Producción registrada.")
            ent_litros.delete(0, tk.END)
            ent_litros.insert(0, "0")
            ent_notas.delete(0, tk.END)
            refrescar_tarjetas()
            cargar_ultimos_registros()
            cargar_alertas()
            cargar_hembras_crias()

    def eliminar_registro():
        seleccion = tabla_registros.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un registro para eliminar.")
            return
        id_registro = seleccion[0]
        if messagebox.askyesno("Confirmar", "¿Eliminar el registro seleccionado?"):
            if basededatos.eliminar_registro_produccion(int(id_registro)):
                messagebox.showinfo("Eliminado", "Registro eliminado.")
                refrescar_tarjetas()
                cargar_ultimos_registros()

    btn_guardar.config(command=guardar_produccion)
    btn_eliminar.config(command=eliminar_registro)

    cargar_ultimos_registros()
    cargar_alertas()
    cargar_hembras_crias()
    tk.Frame(sf, height=20, bg=C["bg_page"]).pack()

# ══════════════════════════════════════════════════════════
#  PANEL — INVENTARIO
# ══════════════════════════════════════════════════════════
def mostrar_inventario(contenedor):
    for widget in contenedor.winfo_children():
        widget.destroy()

    main_frame = tk.Frame(contenedor, bg=C["bg_page"])
    main_frame.pack(fill="both", expand=True)

    header_frame = tk.Frame(main_frame, bg=C["bg_page"])
    header_frame.pack(fill="x", pady=10)
    tk.Label(header_frame, text="Inventario de Ganado",
             font=("Segoe UI", 18, "bold"), bg=C["bg_page"], fg=C["text_title"]).pack(side="left")

    # Barra de búsqueda
    busqueda_frame = tk.Frame(main_frame, bg=C["bg_card"], highlightbackground=C["border"], highlightthickness=1)
    busqueda_frame.pack(fill="x", pady=10)
    tk.Label(busqueda_frame, text="🔍  Buscar por Arete:", bg=C["bg_card"], font=FONT_VALUE, fg=C["text_sub"]).pack(side="left", padx=10)
    ent_buscar = tk.Entry(busqueda_frame, font=FONT_VALUE, bg=C["bg_input"],
                          relief="flat", highlightbackground=C["border"], highlightthickness=1)
    ent_buscar.pack(side="left", fill="x", expand=True, padx=10, ipady=6)

    # Tabla y scrollbar
    tabla_frame = tk.Frame(main_frame, bg=C["bg_page"])
    tabla_frame.pack(fill="both", expand=True, padx=(10, 0))

    columnas = ("ID", "Arete", "Raza", "Sexo", "Estado", "Crias", "Ingreso", "Eventos Médicos")
    tabla = ttk.Treeview(tabla_frame, columns=columnas, show="headings", height=18)
    style = ttk.Style()
    style.configure("Treeview", font=FONT_VALUE, rowheight=28, background=C["bg_card"], fieldbackground=C["bg_card"])
    style.configure("Treeview.Heading", font=FONT_TITLE)
    for col in columnas:
        tabla.heading(col, text=col)
        tabla.column(col, width=110 if col != "Eventos Médicos" else 150, anchor="center")
    scrollbar = ttk.Scrollbar(tabla_frame, orient="vertical", command=tabla.yview)
    tabla.configure(yscrollcommand=scrollbar.set)
    tabla.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Botón para eliminar animal
    btn_frame = tk.Frame(main_frame, bg=C["bg_page"])
    btn_frame.pack(fill="x", pady=(0, 10), padx=20)
    btn_eliminar_animal = tk.Button(btn_frame, text="🗑️  Eliminar animal seleccionado",
                                    font=("Segoe UI", 9, "bold"), bg="#e74c3c", fg="white",
                                    relief="flat", cursor="hand2", activebackground="#c0392b", bd=0)
    btn_eliminar_animal.pack(side="left", ipady=6, padx=10)

    def cargar_datos_tabla(filtro=""):
        """Llena la tabla con los animales y cuenta de eventos médicos."""
        for i in tabla.get_children():
            tabla.delete(i)
        try:
            animales = basededatos.obtener_todos_los_animales(filtro)
            for row in animales:
                animal_id = row[0]
                eventos = basededatos.obtener_historial_animal(animal_id)
                num = len(eventos)
                eventos_str = f"📋 {num} evento(s)" if num > 0 else "0"
                tabla.insert("", "end", values=row + (eventos_str,))
        except Exception as e:
            print(f"Error cargando tabla: {e}")

    tabla.cargar_datos = cargar_datos_tabla
    ent_buscar.bind("<KeyRelease>", lambda e: cargar_datos_tabla(ent_buscar.get()))

    def eliminar_animal_seleccionado():
        """Elimina el animal seleccionado y sus registros relacionados."""
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un animal para eliminar.")
            return
        valores = tabla.item(seleccion[0])["values"]
        animal_id = valores[0]
        arete = valores[1]
        if messagebox.askyesno("Confirmar eliminación",
                               f"¿Está seguro de eliminar al animal '{arete}' (ID {animal_id})?\n\n"
                               "Se borrarán todos sus registros médicos y de producción."):
            if basededatos.eliminar_animal(animal_id):
                messagebox.showinfo("Eliminado", f"Animal '{arete}' eliminado correctamente.")
                cargar_datos_tabla()
            else:
                messagebox.showerror("Error", "No se pudo eliminar el animal.")
    btn_eliminar_animal.config(command=eliminar_animal_seleccionado)

    # ── HOJA DE VIDA (doble clic) ─────────────────────────
    def ver_detalle_animal(event):
        seleccion = tabla.selection()
        if not seleccion:
            return
        valores = tabla.item(seleccion[0], "values")
        id_animal = valores[0]
        arete_animal = valores[1]
        raza_animal = valores[2]
        estado_animal = valores[4]

        vd = tk.Toplevel()
        vd.title(f"Historial Médico — Arete {arete_animal}")
        vd.geometry("1120x880")
        vd.configure(bg=C["bg_page"])
        vd.resizable(True, True)

        # Encabezado de la hoja de vida
        hdr = tk.Frame(vd, bg=C["header_dark"])
        hdr.pack(fill="x")
        hdr_inner = tk.Frame(hdr, bg=C["header_dark"])
        hdr_inner.pack(fill="x", padx=24, pady=16)
        ico_canvas = tk.Canvas(hdr_inner, width=48, height=48, bg=C["header_dark"], highlightthickness=0)
        ico_canvas.pack(side="left")
        ico_canvas.create_oval(2,2,46,46, fill=C["header_mid"], outline="")
        ico_canvas.create_text(25,25, text="🐄", font=("Segoe UI", 18))
        info_hdr = tk.Frame(hdr_inner, bg=C["header_dark"])
        info_hdr.pack(side="left", padx=14)
        tk.Label(info_hdr, text=f"Historial Médico — Arete {arete_animal}",
                 font=("Segoe UI", 16, "bold"), bg=C["header_dark"], fg=C["text_white"]).pack(anchor="w")
        tk.Label(info_hdr, text=f"{valores[3]}  ·  {raza_animal}  ·  {estado_animal}",
                 font=("Segoe UI", 10), bg=C["header_dark"], fg="#7ec8a0").pack(anchor="w")
        badge_frame = tk.Frame(hdr_inner, bg=C["header_dark"])
        badge_frame.pack(side="right")
        badge_lbl = tk.Label(badge_frame, text="— eventos", font=("Segoe UI", 10, "bold"),
                             bg=C["header_mid"], fg="#7ec8a0", padx=12, pady=4, relief="flat")
        badge_lbl.pack()
        def actualizar_badge():
            n = len(basededatos.obtener_historial_animal(id_animal))
            badge_lbl.config(text=f"{n} evento{'s' if n!=1 else ''}")
        actualizar_badge()

        # Canvas con scroll para el contenido
        canvas_main = tk.Canvas(vd, bg=C["bg_page"], highlightthickness=0, bd=0)
        scroll_main = ttk.Scrollbar(vd, orient="vertical", command=canvas_main.yview)
        canvas_main.configure(yscrollcommand=scroll_main.set)
        scroll_main.pack(side="right", fill="y")
        canvas_main.pack(side="left", fill="both", expand=True)

        scroll_frame = tk.Frame(canvas_main, bg=C["bg_page"])
        win_id = canvas_main.create_window((0,0), window=scroll_frame, anchor="nw")
        def _on_canvas_resize(event):
            canvas_main.itemconfig(win_id, width=event.width)
            new_wrap = max(200, event.width//2 - 80)
            try: info_box.config(wraplength=new_wrap)
            except: pass
        canvas_main.bind("<Configure>", _on_canvas_resize)
        scroll_frame.bind("<Configure>", lambda e: canvas_main.configure(scrollregion=canvas_main.bbox("all")))

        def _scroll_mouse(event):
            if event.num==4 or event.delta>0: canvas_main.yview_scroll(-1, "units")
            elif event.num==5 or event.delta<0: canvas_main.yview_scroll(1, "units")
        def _bind_scroll_recursive(widget):
            widget.bind("<MouseWheel>", _scroll_mouse)
            widget.bind("<Button-4>", _scroll_mouse)
            widget.bind("<Button-5>", _scroll_mouse)
            for child in widget.winfo_children():
                _bind_scroll_recursive(child)
        canvas_main.bind("<MouseWheel>", _scroll_mouse)
        canvas_main.bind("<Button-4>", _scroll_mouse)
        canvas_main.bind("<Button-5>", _scroll_mouse)
        vd.bind("<MouseWheel>", _scroll_mouse)
        scroll_frame.bind("<Configure>", lambda e: (canvas_main.configure(scrollregion=canvas_main.bbox("all")), _bind_scroll_recursive(scroll_frame)))

        PAD = dict(padx=20, pady=8)

        # Panel izquierdo: formulario del evento médico
        cols = tk.Frame(scroll_frame, bg=C["bg_page"])
        cols.pack(fill="x", **PAD)
        cols.columnconfigure(0, weight=1)
        cols.columnconfigure(1, minsize=320)
        cols.rowconfigure(0, weight=1)

        frm_card = card(cols)
        frm_card.grid(row=0, column=0, sticky="nsew", padx=(0,8))
        frm_inner = tk.Frame(frm_card, bg=C["bg_card"], padx=18, pady=14)
        frm_inner.pack(fill="both", expand=True)

        tk.Label(frm_inner, text="REGISTRAR EVENTO MÉDICO", font=("Segoe UI", 8, "bold"),
                 bg=C["bg_card"], fg=C["text_sub"]).pack(anchor="w", pady=(0,10))

        campo_label(frm_inner, "Tipo de evento")
        combo_tipo = combo_moderno(frm_inner,
            ["Vacuna","Desparasitación","Enfermedad","Cirugía",
             "Tratamiento Hormonal","Laboratorio","Revisión","Parto","Fallecido","Otro"])
        combo_tipo.current(0)

        campo_label(frm_inner, "Descripción")
        txt_descripcion = texto_moderno(frm_inner, height=4)

        campo_label(frm_inner, "Fecha del evento")
        ent_fecha = entrada_moderna(frm_inner)
        ent_fecha.insert(0, datetime.now().strftime("%Y-%m-%d"))

        campo_label(frm_inner, "Días de retiro sugeridos")
        retiro_frame = tk.Frame(frm_inner, bg=C["retiro_bg"], highlightbackground=C["retiro_border"], highlightthickness=1)
        retiro_frame.pack(fill="x", pady=(0,6))
        retiro_inner = tk.Frame(retiro_frame, bg=C["retiro_bg"], padx=10, pady=7)
        retiro_inner.pack(fill="x")
        dot = tk.Canvas(retiro_inner, width=10, height=10, bg=C["retiro_bg"], highlightthickness=0)
        dot.pack(side="left")
        dot.create_oval(1,1,9,9, fill=C["retiro_fg"], outline="")
        lbl_retiro = tk.Label(retiro_inner, text="0 días", font=("Segoe UI", 10, "bold"), bg=C["retiro_bg"], fg=C["retiro_fg"])
        lbl_retiro.pack(side="left", padx=6)

        campo_label(frm_inner, "Costo del tratamiento ($)")
        ent_costo = entrada_moderna(frm_inner)
        ent_costo.insert(0, "0")

        campo_label(frm_inner, "¿Programar recordatorio?")
        combo_recordatorio = combo_moderno(frm_inner, ["Sí","No","Nota personal"])
        combo_recordatorio.current(1)

        campo_label(frm_inner, "Nota / recordatorio")
        txt_recordatorio = texto_moderno(frm_inner, height=3)
        txt_recordatorio.config(state="disabled", bg="#ececec", fg="#aaaaaa")

        def guardar_evento():
            import re
            tipo = combo_tipo.get()
            desc = txt_descripcion.get("1.0", tk.END).strip()
            fecha = ent_fecha.get()
            costo_str = ent_costo.get().strip()
            costo = float(costo_str) if costo_str else 0.0
            txt_recordatorio.config(state="normal")
            recordatorio = txt_recordatorio.get("1.0", tk.END).strip()
            if combo_recordatorio.get() == "No":
                txt_recordatorio.config(state="disabled", bg="#ececec", fg="#aaaaaa")

            retiro_text = lbl_retiro.cget("text")
            dias_retiro = 0
            match = re.search(r"(\d+)", retiro_text)
            if match:
                dias_retiro = int(match.group(1))

            if not desc:
                messagebox.showwarning("Atención", "Escribe una descripción.")
                return
            ok = basededatos.registrar_evento_completo(id_animal, tipo, desc, fecha, costo, dias_retiro, recordatorio)
            if ok:
                messagebox.showinfo("Guardado", f"Evento registrado:\n• {tipo}\n• {fecha}\n• Costo: ${costo:,.0f}")
                vd.destroy()
                cargar_datos_tabla()
            else:
                messagebox.showerror("Error", "No se pudo guardar.")
        boton_primario(frm_inner, "💾  Guardar evento médico", guardar_evento)

        # Panel derecho: sugerencias y costos
        col_der = tk.Frame(cols, bg=C["bg_page"])
        col_der.grid(row=0, column=1, sticky="nsew", padx=(8,0))

        sug_card = card(col_der)
        sug_card.pack(fill="x", pady=(0,8))
        sug_inner = tk.Frame(sug_card, bg=C["bg_card"], padx=16, pady=14)
        sug_inner.pack(fill="both")
        tk.Label(sug_inner, text="SUGERENCIAS", font=("Segoe UI", 8, "bold"), bg=C["bg_card"], fg=C["text_sub"]).pack(anchor="w", pady=(0,6))
        lista_sug = tk.Listbox(sug_inner, font=FONT_VALUE, bg=C["bg_input"], fg=C["text_title"],
                               selectbackground=C["pill_green_bg"], selectforeground=C["pill_green_fg"],
                               relief="flat", highlightthickness=1, highlightbackground=C["border"],
                               activestyle="none", height=7)
        lista_sug.pack(fill="x")
        info_box_frame = tk.Frame(sug_inner, bg=C["info_bg"], highlightbackground=C["info_border"],
                                  highlightthickness=1, height=70)
        info_box_frame.pack(fill="x", pady=(6,0))
        info_box_frame.pack_propagate(False)
        info_box = tk.Label(info_box_frame, text="", font=("Segoe UI", 9), wraplength=260,
                            bg=C["info_bg"], fg=C["info_fg"], justify="left", padx=10, pady=6, anchor="nw")
        info_box.pack(fill="both", expand=True)

        cost_card = card(col_der)
        cost_card.pack(fill="x", pady=(0,8))
        cost_inner = tk.Frame(cost_card, bg=C["bg_card"], padx=16, pady=14)
        cost_inner.pack(fill="both")
        tk.Label(cost_inner, text="COSTOS ACUMULADOS", font=("Segoe UI", 8, "bold"), bg=C["bg_card"], fg=C["text_sub"]).pack(anchor="w", pady=(0,8))
        costos_frame = tk.Frame(cost_inner, bg=C["bg_card"])
        costos_frame.pack(fill="x")

        def actualizar_costos():
            for w in costos_frame.winfo_children():
                w.destroy()
            try:
                conn = basededatos.obtener_conexion()
                cur = conn.cursor()
                cur.execute("SELECT tipo, SUM(costo) FROM eventos_salud WHERE animal_id=? GROUP BY tipo", (id_animal,))
                filas = cur.fetchall()
                total_c = 0
                for f in filas:
                    row = tk.Frame(costos_frame, bg=C["bg_card"])
                    row.pack(fill="x")
                    tk.Frame(row, bg=C["border"], height=1).pack(fill="x")
                    inner = tk.Frame(row, bg=C["bg_card"])
                    inner.pack(fill="x", pady=4)
                    tk.Label(inner, text=f[0], font=FONT_VALUE, bg=C["bg_card"], fg=C["text_sub"]).pack(side="left")
                    tk.Label(inner, text=f"${f[1]:,.0f}", font=("Segoe UI", 10, "bold"), bg=C["bg_card"], fg=C["text_title"]).pack(side="right")
                    total_c += f[1]
                sep = tk.Frame(costos_frame, bg=C["header_mid"], height=1)
                sep.pack(fill="x", pady=4)
                tot_row = tk.Frame(costos_frame, bg=C["bg_card"])
                tot_row.pack(fill="x")
                tk.Label(tot_row, text="Total acumulado", font=("Segoe UI", 10, "bold"), bg=C["bg_card"], fg=C["text_title"]).pack(side="left")
                tk.Label(tot_row, text=f"${total_c:,.0f}", font=("Segoe UI", 11, "bold"), bg=C["bg_card"], fg=C["accent"]).pack(side="right")
                conn.close()
            except Exception as e:
                print(f"Error costos: {e}")

        actualizar_costos()

        # --- Lógica de sugerencias de retiro y recordatorios ---
        def sincronizar_recordatorio():
            if combo_recordatorio.get() == "Sí":
                dias_txt = lbl_retiro.cget("text")
                msg = f"Recordatorio programado: retiro {dias_txt}"
                contenido = txt_recordatorio.get("1.0", tk.END).strip()
                if not contenido or "Recordatorio programado" in contenido:
                    txt_recordatorio.delete("1.0", tk.END)
                    txt_recordatorio.insert("1.0", msg)

        retiro_data = {
            "Vacuna": {"default": "21 días", "IBR": "21 días", "BVD": "21 días",
                       "Leptospirosis": "28 días", "Clostridiosis 7-way": "14 días",
                       "Brucelosis (RB51)": "30 días", "Rabia": "14 días"},
            "Desparasitación": {"default": "28 días", "Ivermectina": "28 días",
                                "Albendazol": "14 días", "Levamisol": "21 días",
                                "Moxidectina": "28 días"},
            "Enfermedad": {"default": "7–40 días"},
            "Cirugía": {"default": "30 días"},
            "Tratamiento Hormonal": {"default": "21 días"},
            "Laboratorio": {"default": "0 días"},
            "Revisión": {"default": "0 días"},
            "Parto": {"default": "60–90 días de descanso"},
            "Fallecido": {"default": "0 días"},
            "Otro": {"default": "Consultar etiqueta"},
        }
        sugerencias_dict = {
            "Vacuna": ["IBR","BVD","Leptospirosis","Clostridiosis 7-way","Brucelosis (RB51)","Rabia"],
            "Desparasitación": ["Ivermectina","Albendazol","Levamisol","Moxidectina"],
            "Enfermedad": ["Mastitis Clínica","Neumonía","Fiebre Aftosa","Anaplasmosis","Diarrea Neonatal"],
            "Cirugía": ["Castración","Descornadura","Cirugía de ombligo"],
            "Tratamiento Hormonal": ["Sincronización de celos","Inseminación artificial"],
            "Laboratorio": ["Análisis de sangre","Análisis de materia fecal"],
            "Revisión": ["Revisión general","Ecografía reproductiva"],
            "Parto": ["Parto asistido","Atención post-parto"],
            "Fallecido": [], "Otro": [],
        }
        descs = {
            "IBR": "Rinotraqueítis Infecciosa Bovina.",
            "BVD": "Diarrea Viral Bovina.",
            "Leptospirosis": "Previene abortos.",
            "Clostridiosis 7-way": "Protege contra gangrena.",
            "Brucelosis (RB51)": "Enfermedad reportable.",
            "Rabia": "Protección contra rabia.",
            "Ivermectina": "Desparasitante interno y externo.",
            "Albendazol": "Efectivo contra fasciola.",
            "Levamisol": "Amplio espectro.",
            "Moxidectina": "Persistente.",
            "Mastitis Clínica": "Inflamación de ubre.",
            "Neumonía": "Infección respiratoria.",
            "Fiebre Aftosa": "Enfermedad viral.",
            "Anaplasmosis": "Transmitida por garrapatas.",
            "Diarrea Neonatal": "Causa muerte en terneros.",
            "Castración": "Procedimiento quirúrgico.",
            "Descornadura": "Eliminación de cuernos.",
            "Cirugía de ombligo": "Infección neonatal.",
            "Sincronización de celos": "Protocolo PGF2α + GnRH.",
            "Inseminación artificial": "Semen seleccionado.",
            "Análisis de sangre": "Control nutricional.",
            "Análisis de materia fecal": "Diagnóstico de parásitos.",
            "Revisión general": "Examen clínico completo.",
            "Ecografía reproductiva": "Diagnóstico de gestación.",
            "Parto asistido": "Ayuda durante el parto.",
            "Atención post-parto": "Control posterior.",
        }

        def actualizar_sugerencias(*args):
            lista_sug.delete(0, tk.END)
            info_box.config(text="")
            tipo = combo_tipo.get()
            data = retiro_data.get(tipo, {"default": "0 días"})
            lbl_retiro.config(text=data.get("default", "0 días"))
            for item in sugerencias_dict.get(tipo, []):
                lista_sug.insert(tk.END, item)
            def mostrar_info(evt):
                try:
                    idx = lista_sug.curselection()[0]
                    item = lista_sug.get(idx)
                    info_box.config(text=descs.get(item, "Sin descripción."))
                    if tipo in retiro_data and item in retiro_data[tipo]:
                        lbl_retiro.config(text=retiro_data[tipo][item])
                        sincronizar_recordatorio()
                except: pass
            lista_sug.bind("<<ListboxSelect>>", mostrar_info)
            sincronizar_recordatorio()

        combo_tipo.bind("<<ComboboxSelected>>", actualizar_sugerencias)
        actualizar_sugerencias()

        def actualizar_recordatorio(*args):
            opcion = combo_recordatorio.get()
            txt_recordatorio.config(state="normal")
            txt_recordatorio.delete("1.0", tk.END)
            if opcion == "No":
                txt_recordatorio.config(state="disabled", bg="#ececec", fg="#aaaaaa")
            elif opcion == "Sí":
                txt_recordatorio.config(bg=C["bg_input"], fg=C["text_title"])
                sincronizar_recordatorio()
            elif opcion == "Nota personal":
                txt_recordatorio.config(bg=C["bg_input"], fg=C["text_title"])
                txt_recordatorio.insert("1.0", "Escribe aquí tu nota personal...")
        combo_recordatorio.bind("<<ComboboxSelected>>", actualizar_recordatorio)

        # --- Historial de eventos médicos ---
        hist_card = card(scroll_frame)
        hist_card.pack(fill="x", **PAD)
        hist_inner = tk.Frame(hist_card, bg=C["bg_card"], padx=18, pady=14)
        hist_inner.pack(fill="both")
        tk.Label(hist_inner, text="HISTORIAL DE EVENTOS MÉDICOS", font=("Segoe UI", 8, "bold"),
                 bg=C["bg_card"], fg=C["text_sub"]).pack(anchor="w", pady=(0,8))
        hdr_hist = tk.Frame(hist_inner, bg=C["bg_page"])
        hdr_hist.pack(fill="x", pady=(0,4))
        for col_txt, w in [("Fecha", 100), ("Tipo", 120), ("Descripción", 400)]:
            tk.Label(hdr_hist, text=col_txt.upper(), font=("Segoe UI", 8, "bold"),
                     bg=C["bg_page"], fg=C["text_sub"], width=w//8).pack(side="left", padx=4)
        hist_rows_frame = tk.Frame(hist_inner, bg=C["bg_card"])
        hist_rows_frame.pack(fill="x")
        def cargar_historial():
            for w in hist_rows_frame.winfo_children():
                w.destroy()
            eventos = basededatos.obtener_historial_animal(id_animal)
            if not eventos:
                tk.Label(hist_rows_frame, text="Sin eventos médicos registrados.",
                         font=FONT_VALUE, bg=C["bg_card"], fg=C["text_sub"], pady=12).pack()
                return
            for ev in eventos:
                tipo_ev, desc_ev, fecha_ev = ev[0], ev[1], ev[2]
                color = tipo_a_color(tipo_ev)
                row_frame = tk.Frame(hist_rows_frame, bg=C["bg_input"], highlightbackground=C["border"], highlightthickness=1)
                row_frame.pack(fill="x", pady=3)
                inner_r = tk.Frame(row_frame, bg=C["bg_input"], padx=10, pady=8)
                inner_r.pack(fill="x")
                tk.Label(inner_r, text=fecha_ev, font=("Segoe UI", 9), bg=C["bg_input"], fg=C["text_sub"], width=12, anchor="w").pack(side="left")
                p = pill_label(inner_r, tipo_ev, color)
                p.pack(side="left", padx=6)
                tk.Label(inner_r, text=desc_ev, font=FONT_VALUE, bg=C["bg_input"], fg=C["text_title"],
                         anchor="w", wraplength=500).pack(side="left", padx=6)

        # --- Gráfica resumen de salud ---
        grafica_card = card(scroll_frame)
        grafica_card.pack(fill="x", **PAD)
        grafica_inner = tk.Frame(grafica_card, bg=C["bg_card"], padx=18, pady=14)
        grafica_inner.pack(fill="both")
        tk.Label(grafica_inner, text="RESUMEN GRÁFICO DE SALUD", font=("Segoe UI", 8, "bold"),
                 bg=C["bg_card"], fg=C["text_sub"]).pack(anchor="w", pady=(0,8))
        grafica_frame = tk.Frame(grafica_inner, bg=C["bg_card"])
        grafica_frame.pack(fill="both")
        def generar_grafica():
            for w in grafica_frame.winfo_children():
                w.destroy()
            generar_grafica_animal(id_animal, grafica_frame)
            actualizar_costos()
        cargar_historial()
        generar_grafica()

    tabla.bind("<Double-1>", ver_detalle_animal)
    cargar_datos_tabla()
    return tabla

# ══════════════════════════════════════════════════════════
#  GRÁFICA MATPLOTLIB – resumen de eventos por tipo
# ══════════════════════════════════════════════════════════
def generar_grafica_animal(id_animal, frame_grafica):
    datos_eventos = basededatos.obtener_resumen_salud(id_animal)
    if not datos_eventos:
        tk.Label(frame_grafica, text="Sin historial médico registrado.",
                 fg=C["text_sub"], bg=C["bg_card"], font=FONT_VALUE, pady=20).pack()
        return
    categorias = [d[0] for d in datos_eventos]
    cantidades = [d[1] for d in datos_eventos]
    colores_barra = {
        "Vacuna":"#27ae60","Desparasitación":"#3498db","Enfermedad":"#e74c3c",
        "Cirugía":"#e67e22","Tratamiento Hormonal":"#9b59b6","Laboratorio":"#1abc9c",
        "Revisión":"#2980b9","Parto":"#f39c12","Fallecido":"#7f8c8d","Otro":"#95a5a6",
    }
    colors = [colores_barra.get(c,"#bdc3c7") for c in categorias]
    fig, ax = plt.subplots(figsize=(8,3.5))
    fig.patch.set_facecolor(C["bg_card"])
    ax.set_facecolor(C["bg_input"])
    bars = ax.bar(categorias, cantidades, color=colors, width=0.5, edgecolor="none", zorder=2)
    for bar, val in zip(bars, cantidades):
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.05, str(val),
                ha="center", va="bottom", fontsize=9, color=C["text_sub"])
    ax.set_title("Resumen clínico del animal", fontsize=11, color=C["text_title"], pad=10, fontweight="bold")
    ax.set_ylabel("Cantidad de eventos", fontsize=9, color=C["text_sub"])
    ax.tick_params(colors=C["text_sub"], labelsize=8)
    ax.spines[["top","right","left"]].set_visible(False)
    ax.spines["bottom"].set_color(C["border"])
    ax.yaxis.set_visible(False)
    ax.grid(axis="y", color=C["border"], linewidth=0.5, zorder=1)
    fig.tight_layout()
    canvas = FigureCanvasTkAgg(fig, master=frame_grafica)
    canvas.draw()
    canvas.get_tk_widget().pack(pady=6, fill="x")

# ══════════════════════════════════════════════════════════
#  REPORTES en PDF
# ══════════════════════════════════════════════════════════
def recopilar_datos_reporte(inventario=True, historial=True, produccion=True, graficas=True):
    """Obtiene los DataFrames desde la BD para armar el reporte."""
    datos = {}
    conn = basededatos.obtener_conexion()
    if inventario:
        df_inv = pd.read_sql_query("SELECT id, arete, raza, sexo, estado, crias, fecha_ingreso FROM animales ORDER BY id", conn)
        datos['inventario'] = df_inv
    if historial:
        df_hist = pd.read_sql_query("""
            SELECT e.id, a.arete, e.tipo, e.descripcion, e.fecha, e.costo, e.dias_retiro, e.recordatorio
            FROM eventos_salud e JOIN animales a ON e.animal_id = a.id ORDER BY e.fecha DESC
        """, conn)
        datos['historial'] = df_hist
    if produccion:
        df_prod = pd.read_sql_query("""
            SELECT a.arete, p.fecha, p.litros, p.notas
            FROM produccion_leche_animal p
            JOIN animales a ON p.animal_id = a.id
            ORDER BY p.fecha DESC
        """, conn)
        datos['produccion'] = df_prod

    df_estado = pd.read_sql_query("SELECT estado, COUNT(*) as cantidad FROM animales GROUP BY estado", conn)
    datos['estado_dist'] = df_estado
    df_prod_30 = pd.read_sql_query("""
        SELECT fecha, SUM(litros) as total FROM produccion_leche_animal
        WHERE fecha >= date('now','localtime', '-30 days')
        GROUP BY fecha ORDER BY fecha
    """, conn)
    datos['prod_30'] = df_prod_30
    df_tipos = pd.read_sql_query("SELECT tipo, COUNT(*) as cantidad FROM eventos_salud GROUP BY tipo", conn)
    datos['tipos_eventos'] = df_tipos
    conn.close()
    return datos

def generar_vista_previa(parent_frame):
    """Muestra las gráficas en el panel de vista previa."""
    datos = recopilar_datos_reporte()
    for w in parent_frame.winfo_children():
        w.destroy()
    tk.Label(parent_frame, text="Distribución del hato por estado",
             font=("Segoe UI", 10, "bold"), bg=C["bg_card"], fg=C["text_title"]).pack(anchor="w", pady=(10,5))
    fig1, ax1 = plt.subplots(figsize=(6,4))
    fig1.patch.set_facecolor(C["bg_card"])
    ax1.set_facecolor(C["bg_card"])
    df_est = datos.get('estado_dist', pd.DataFrame())
    if not df_est.empty:
        valores = df_est['cantidad'].values
        etiquetas = df_est['estado'].values
        colores = ['#27ae60','#3498db','#f39c12','#e74c3c','#9b59b6']
        ax1.pie(valores, labels=etiquetas, autopct='%1.1f%%', startangle=90,
                colors=colores[:len(valores)], textprops={'color':C["text_title"]})
        ax1.set_title("Animales por estado", color=C["text_title"])
    else:
        ax1.text(0.5,0.5,"Sin datos", ha='center', va='center', color=C["text_sub"]); ax1.set_axis_off()
    canvas1 = FigureCanvasTkAgg(fig1, master=parent_frame)
    canvas1.draw()
    canvas1.get_tk_widget().pack(pady=5, fill="x", padx=10)

    tk.Label(parent_frame, text="Producción de leche (últimos 30 días)",
             font=("Segoe UI", 10, "bold"), bg=C["bg_card"], fg=C["text_title"]).pack(anchor="w", pady=(20,5))
    fig2, ax2 = plt.subplots(figsize=(6,3))
    fig2.patch.set_facecolor(C["bg_card"])
    ax2.set_facecolor(C["bg_input"])
    df_prod = datos.get('prod_30', pd.DataFrame())
    if not df_prod.empty:
        ax2.plot(df_prod['fecha'], df_prod['total'], marker='o', color=C["accent"], linewidth=2)
        ax2.fill_between(df_prod['fecha'], df_prod['total'], alpha=0.3, color=C["accent"])
        ax2.set_ylabel("Litros", color=C["text_sub"])
        ax2.tick_params(axis='x', rotation=45, colors=C["text_sub"])
        ax2.tick_params(axis='y', colors=C["text_sub"])
        ax2.spines[['top','right']].set_visible(False)
        ax2.spines[['left','bottom']].set_color(C["border"])
        ax2.grid(True, linestyle='--', alpha=0.5, color=C["border"])
    else:
        ax2.text(0.5,0.5,"Sin datos de producción", ha='center', va='center', color=C["text_sub"]); ax2.set_axis_off()
    fig2.tight_layout()
    canvas2 = FigureCanvasTkAgg(fig2, master=parent_frame)
    canvas2.draw()
    canvas2.get_tk_widget().pack(pady=5, fill="x", padx=10)

    tk.Label(parent_frame, text="Eventos médicos por tipo",
             font=("Segoe UI", 10, "bold"), bg=C["bg_card"], fg=C["text_title"]).pack(anchor="w", pady=(20,5))
    fig3, ax3 = plt.subplots(figsize=(6,4))
    fig3.patch.set_facecolor(C["bg_card"])
    ax3.set_facecolor(C["bg_card"])
    df_tipos = datos.get('tipos_eventos', pd.DataFrame())
    if not df_tipos.empty:
        valores = df_tipos['cantidad'].values
        etiquetas = df_tipos['tipo'].values
        ax3.pie(valores, labels=etiquetas, autopct='%1.1f%%', startangle=90,
                colors=plt.cm.Paired.colors, textprops={'color':C["text_title"]})
        ax3.set_title("Distribución de eventos", color=C["text_title"])
    else:
        ax3.text(0.5,0.5,"Sin eventos registrados", ha='center', va='center', color=C["text_sub"]); ax3.set_axis_off()
    canvas3 = FigureCanvasTkAgg(fig3, master=parent_frame)
    canvas3.draw()
    canvas3.get_tk_widget().pack(pady=5, fill="x", padx=10)

def exportar_pdf(datos):
    """Genera un archivo PDF con tablas y gráficos usando matplotlib."""
    from tkinter import filedialog
    from matplotlib.backends.backend_pdf import PdfPages
    archivo = filedialog.asksaveasfilename(defaultextension=".pdf",
                                           filetypes=[("PDF files", "*.pdf")],
                                           title="Guardar reporte PDF")
    if not archivo:
        return
    try:
        with PdfPages(archivo) as pdf:
            fig_titulo = plt.figure(figsize=(8.5,11))
            fig_titulo.patch.set_facecolor('white')
            ax_tit = fig_titulo.add_subplot(111)
            ax_tit.set_axis_off()
            ax_tit.text(0.5,0.7,"REPORTE VACUNOS", ha='center', fontsize=28, fontweight='bold', color='#1a3a2a')
            ax_tit.text(0.5,0.6,f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}", ha='center', fontsize=12, color='#5a7a65')
            ax_tit.text(0.5,0.5,"Gestión Ganadera", ha='center', fontsize=16, color='#2d6a4f')
            pdf.savefig(fig_titulo, bbox_inches='tight')
            plt.close(fig_titulo)

            def tabla_a_figura(df, titulo, col_width=2.5, row_height=0.4):
                if df.empty:
                    fig = plt.figure(figsize=(8,2))
                    ax = fig.add_subplot(111)
                    ax.set_axis_off()
                    ax.text(0.5,0.5,"No hay datos disponibles", ha='center', va='center', fontsize=12)
                    return fig
                fig, ax = plt.subplots(figsize=(max(8, len(df.columns)*col_width), len(df)*row_height+1.5))
                ax.axis('tight')
                ax.axis('off')
                tabla = ax.table(cellText=df.values, colLabels=df.columns, cellLoc='center', loc='center',
                                 colColours=[C["header_mid"]]*len(df.columns))
                tabla.auto_set_font_size(False)
                tabla.set_fontsize(8)
                for (i,j), cell in tabla.get_celld().items():
                    if i==0:
                        cell.set_text_props(color='white', fontweight='bold')
                        cell.set_facecolor(C["header_dark"])
                    else:
                        cell.set_facecolor('#f9f9f9' if i%2==0 else 'white')
                ax.set_title(titulo, fontsize=14, fontweight='bold', pad=20, color=C["text_title"])
                return fig

            if 'inventario' in datos and not datos['inventario'].empty:
                pdf.savefig(tabla_a_figura(datos['inventario'], "Inventario de Animales"), bbox_inches='tight')
            if 'historial' in datos and not datos['historial'].empty:
                pdf.savefig(tabla_a_figura(datos['historial'].head(50), "Historial Médico (últimos 50 eventos)"), bbox_inches='tight')
            if 'produccion' in datos and not datos['produccion'].empty:
                pdf.savefig(tabla_a_figura(datos['produccion'].head(30), "Producción Lechera (últimos 30 días)"), bbox_inches='tight')
            if 'estado_dist' in datos and not datos['estado_dist'].empty:
                fig_pie, ax_pie = plt.subplots(figsize=(8,6))
                fig_pie.patch.set_facecolor('white')
                ax_pie.pie(datos['estado_dist']['cantidad'], labels=datos['estado_dist']['estado'], autopct='%1.1f%%', startangle=90)
                ax_pie.set_title("Distribución por Estado", fontsize=14, fontweight='bold')
                pdf.savefig(fig_pie, bbox_inches='tight')
                plt.close(fig_pie)
            if 'prod_30' in datos and not datos['prod_30'].empty:
                fig_line, ax_line = plt.subplots(figsize=(10,5))
                fig_line.patch.set_facecolor('white')
                ax_line.plot(datos['prod_30']['fecha'], datos['prod_30']['total'], marker='o', color='#27ae60')
                ax_line.fill_between(datos['prod_30']['fecha'], datos['prod_30']['total'], alpha=0.3, color='#27ae60')
                ax_line.set_title("Producción Lechera (últimos 30 días)", fontsize=14, fontweight='bold')
                ax_line.set_xlabel("Fecha"); ax_line.set_ylabel("Litros")
                ax_line.tick_params(axis='x', rotation=45)
                ax_line.grid(True, linestyle='--', alpha=0.7)
                fig_line.tight_layout()
                pdf.savefig(fig_line, bbox_inches='tight')
                plt.close(fig_line)
            if 'tipos_eventos' in datos and not datos['tipos_eventos'].empty:
                fig_pie2, ax_pie2 = plt.subplots(figsize=(8,6))
                fig_pie2.patch.set_facecolor('white')
                ax_pie2.pie(datos['tipos_eventos']['cantidad'], labels=datos['tipos_eventos']['tipo'], autopct='%1.1f%%', startangle=90)
                ax_pie2.set_title("Eventos Médicos por Tipo", fontsize=14, fontweight='bold')
                pdf.savefig(fig_pie2, bbox_inches='tight')
                plt.close(fig_pie2)
        messagebox.showinfo("Reporte PDF", f"Reporte guardado exitosamente en:\n{archivo}")
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo generar el PDF:\n{e}")

def mostrar_reportes(contenedor):
    for widget in contenedor.winfo_children():
        widget.destroy()

    main_panel = tk.Frame(contenedor, bg=C["bg_page"])
    main_panel.pack(fill="both", expand=True, padx=20, pady=20)

    left_panel = tk.Frame(main_panel, bg=C["bg_card"], relief="flat",
                          highlightbackground=C["border"], highlightthickness=1)
    left_panel.pack(side="left", fill="y", padx=(0,10))
    right_panel = tk.Frame(main_panel, bg=C["bg_card"], relief="flat",
                           highlightbackground=C["border"], highlightthickness=1)
    right_panel.pack(side="right", fill="both", expand=True)

    header_left = tk.Frame(left_panel, bg=C["bg_card"])
    header_left.pack(fill="x", padx=20, pady=(20,10))
    tk.Label(header_left, text="📊  GENERAR REPORTE PDF",
             font=("Segoe UI", 14, "bold"), bg=C["bg_card"], fg=C["text_title"]).pack(anchor="w")

    opciones_frame = tk.Frame(left_panel, bg=C["bg_card"])
    opciones_frame.pack(fill="x", padx=20, pady=(10,15))
    incluir_inventario = tk.BooleanVar(value=True)
    incluir_historial = tk.BooleanVar(value=True)
    incluir_produccion = tk.BooleanVar(value=True)
    incluir_graficas = tk.BooleanVar(value=True)

    def crear_check(parent, texto, variable):
        cb = tk.Checkbutton(parent, text=texto, variable=variable, bg=C["bg_card"],
                            font=FONT_VALUE, activebackground=C["bg_card"],
                            selectcolor=C["bg_card"], fg=C["text_title"])
        cb.pack(anchor="w", pady=2)
    crear_check(opciones_frame, "📋 Inventario completo de animales", incluir_inventario)
    crear_check(opciones_frame, "💉 Historial médico (todos los eventos)", incluir_historial)
    crear_check(opciones_frame, "🥛 Resumen de producción lechera", incluir_produccion)
    crear_check(opciones_frame, "📈 Gráficas estadísticas", incluir_graficas)

    def generar_reporte():
        datos = recopilar_datos_reporte(
            inventario=incluir_inventario.get(),
            historial=incluir_historial.get(),
            produccion=incluir_produccion.get(),
            graficas=incluir_graficas.get()
        )
        if not any([incluir_inventario.get(), incluir_historial.get(),
                    incluir_produccion.get(), incluir_graficas.get()]):
            messagebox.showwarning("Selección vacía", "Selecciona al menos un contenido.")
            return
        exportar_pdf(datos)

    btn_generar = tk.Button(left_panel, text="📄  GENERAR REPORTE PDF", font=FONT_BTN,
                            bg=C["accent"], fg="white", relief="flat", cursor="hand2",
                            activebackground=C["accent_hover"], command=generar_reporte)
    btn_generar.pack(fill="x", padx=20, pady=(10,20), ipady=10)

    header_right = tk.Frame(right_panel, bg=C["bg_card"])
    header_right.pack(fill="x", padx=20, pady=(20,5))
    tk.Label(header_right, text="📈  VISTA PREVIA — ESTADÍSTICAS DEL HATO",
             font=("Segoe UI", 12, "bold"), bg=C["bg_card"], fg=C["text_title"]).pack(anchor="w")

    canvas_preview = tk.Canvas(right_panel, bg=C["bg_card"], highlightthickness=0)
    scroll_preview = ttk.Scrollbar(right_panel, orient="vertical", command=canvas_preview.yview)
    canvas_preview.configure(yscrollcommand=scroll_preview.set)
    scroll_preview.pack(side="right", fill="y")
    canvas_preview.pack(side="left", fill="both", expand=True)

    preview_frame = tk.Frame(canvas_preview, bg=C["bg_card"])
    canvas_preview.create_window((0,0), window=preview_frame, anchor="nw")
    preview_frame.bind("<Configure>", lambda e: canvas_preview.configure(scrollregion=canvas_preview.bbox("all")))

    # Scroll de la vista previa con la rueda del mouse
    def _scroll_preview(event):
        try:
            if canvas_preview.winfo_exists():
                if event.delta:
                    canvas_preview.yview_scroll(int(-1 * event.delta / 120), "units")
                elif event.num == 4:
                    canvas_preview.yview_scroll(-1, "units")
                elif event.num == 5:
                    canvas_preview.yview_scroll(1, "units")
        except tk.TclError:
            pass

    canvas_preview.bind("<MouseWheel>", _scroll_preview)
    canvas_preview.bind("<Button-4>", _scroll_preview)
    canvas_preview.bind("<Button-5>", _scroll_preview)
    canvas_preview.bind("<Enter>", lambda e: canvas_preview.focus_set())
    ventana_principal = contenedor.winfo_toplevel()
    ventana_principal.unbind("<MouseWheel>")
    ventana_principal.unbind("<Button-4>")
    ventana_principal.unbind("<Button-5>")
    ventana_principal.bind("<MouseWheel>", _scroll_preview)
    ventana_principal.bind("<Button-4>", _scroll_preview)
    ventana_principal.bind("<Button-5>", _scroll_preview)
    def _on_destroy_report(event):
        ventana_principal.unbind("<MouseWheel>")
        ventana_principal.unbind("<Button-4>")
        ventana_principal.unbind("<Button-5>")
    contenedor.bind("<Destroy>", _on_destroy_report)

    generar_vista_previa(preview_frame)

# ══════════════════════════════════════════════════════════
#  FONDO DE PANTALLA
# ══════════════════════════════════════════════════════════
def poner_fondo_ventana(ventana):
    ruta_fondo = os.path.join(os.path.dirname(__file__), "img", "fondo.jpg")
    try:
        from PIL import Image, ImageFilter, ImageOps, ImageTk
        with Image.open(ruta_fondo) as archivo_fondo:
            imagen_original = archivo_fondo.convert("RGB")
    except (ImportError, OSError) as e:
        print("No se pudo cargar la imagen de fondo:", e)
        return

    fondo = tk.Label(ventana, bd=0, highlightthickness=0)
    fondo.place(x=0, y=0, relwidth=1, relheight=1)
    redimensionado = {"after_id": None}

    def actualizar_fondo(ancho, alto):
        redimensionado["after_id"] = None
        tamano = (max(1, ancho), max(1, alto))
        imagen = ImageOps.fit(imagen_original, tamano, method=Image.LANCZOS)
        imagen = imagen.filter(ImageFilter.GaussianBlur(radius=7))
        imagen = Image.blend(imagen, Image.new("RGB", tamano, C["bg_page"]), 0.58)
        imagen_tk = ImageTk.PhotoImage(imagen)
        fondo.configure(image=imagen_tk)
        fondo.image = imagen_tk

    def al_redimensionar(event):
        if event.widget is not ventana:
            return
        if redimensionado["after_id"] is not None:
            ventana.after_cancel(redimensionado["after_id"])
        redimensionado["after_id"] = ventana.after(
            100, actualizar_fondo, event.width, event.height
        )

    ventana.bind("<Configure>", al_redimensionar, add="+")
    actualizar_fondo(1200, 760)
    fondo.lower()

# ══════════════════════════════════════════════════════════
#  VENTANA PRINCIPAL
# ══════════════════════════════════════════════════════════
def menu():
    basededatos.crear_tablas()
    ventana = tk.Tk()
    ventana.withdraw()
    # Icono de la aplicación
    try:
        ruta_icono = os.path.join(os.path.dirname(__file__), "img", "ico.png")
        icono = tk.PhotoImage(file=ruta_icono)
        ventana.iconphoto(False, icono)
    except Exception as e:
        print("No se pudo cargar el icono de ventana:", e)

    ventana.title("VACUNOS — Gestión Ganadera")
    ventana.geometry("1200x760")
    ventana.configure(bg=C["bg_page"])
    poner_fondo_ventana(ventana)

    # Barra lateral
    sidebar = tk.Frame(ventana, bg=C["sidebar"], width=230)
    sidebar.pack(side="left", fill="y")
    logo_frame = tk.Frame(sidebar, bg=C["header_dark"], pady=20)
    logo_frame.pack(fill="x")

    # Imagen de identidad (vaca) o emoji si no existe
    ruta_imagen_lateral = os.path.join(os.path.dirname(__file__), "img", "vacunos.png")
    if os.path.exists(ruta_imagen_lateral):
        try:
            from PIL import Image, ImageTk
            img_pil = Image.open(ruta_imagen_lateral)
            img_pil.thumbnail((140, 140), Image.LANCZOS)
            imagen_lateral = ImageTk.PhotoImage(img_pil)
        except ImportError:
            imagen_lateral = tk.PhotoImage(file=ruta_imagen_lateral)
        lbl_img = tk.Label(logo_frame, image=imagen_lateral, bg=C["header_dark"])
        lbl_img.image = imagen_lateral
        lbl_img.pack(pady=(0, 10))
    else:
        tk.Label(logo_frame, text="🐄", font=("Segoe UI", 30), bg=C["header_dark"]).pack(pady=(0, 10))

    # Títulos de la aplicación
    tk.Label(logo_frame, text="VACUNOS", font=("Segoe UI", 16, "bold"),
             bg=C["header_dark"], fg=C["text_white"]).pack()
    tk.Label(logo_frame, text="Gestión Ganadera", font=("Segoe UI", 9),
             bg=C["header_dark"], fg="#7ec8a0").pack()
    tk.Frame(sidebar, bg=C["header_mid"], height=1).pack(fill="x")

    area_trabajo = tk.Frame(ventana, bg=C["bg_page"])
    area_trabajo.pack(side="right", expand=True, fill="both", padx=20, pady=20)

    def crear_boton_menu(texto, comando):
        btn = tk.Button(sidebar, text=texto, font=("Segoe UI", 10, "bold"),
                        bg=C["sidebar_btn"], fg="white", bd=0,
                        padx=20, pady=14, activebackground=C["accent"],
                        cursor="hand2", anchor="w", command=comando)
        btn.pack(fill="x", pady=1)
        return btn

    crear_boton_menu("📊  Resumen General", lambda: mostrar_resumen(area_trabajo))
    crear_boton_menu("🐄  Inventario de Ganado", lambda: mostrar_inventario(area_trabajo))
    crear_boton_menu("➕  Registrar Animal", lambda: abrir_formulario(mostrar_inventario(area_trabajo)))
    crear_boton_menu("📂  Reportes (PDF)", lambda: mostrar_reportes(area_trabajo))
    crear_boton_menu("⚙️  Configuración", None)

    mostrar_resumen(area_trabajo)
    ventana.deiconify()
    ventana.mainloop()

if __name__ == "__main__":
    menu()
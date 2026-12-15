"""Ventana modal para registrar un nuevo animal en VACUNOS.

Construye el formulario de captura con validación de campos obligatorios, control
de aretes duplicados en base de datos, ajuste dinámico de estados según el sexo
y actualización de la tabla de inventario al guardar.
"""
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

import basededatos
from interfaz.estilos import C, FONT_BTN, FONT_LABEL, FONT_VALUE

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
        except ValueError:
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
              bg=C["accent"], fg=C["accent_fg"], relief="flat", cursor="hand2",
              activebackground=C["accent_hover"],
              command=_guardar).pack(fill="x", ipady=11)

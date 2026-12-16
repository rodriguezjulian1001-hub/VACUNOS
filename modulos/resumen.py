"""Panel de control y resumen general del hato en VACUNOS.

Muestra las métricas principales del ganado en tarjetas, permite registrar y
eliminar producción lechera por animal, y lista alertas veterinarias y hembras
con crías con actualización dinámica.
"""

from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk

import basededatos
from interfaz.estilos import C, FONT_VALUE, aplicar_estilo_ttk


def mostrar_resumen(contenedor, abrir_hoja_clinica=None):
    aplicar_estilo_ttk()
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
    tk.Label(
        tit,
        text="Panel de Control",
        font=("Segoe UI", 22, "bold"),
        bg=C["bg_page"],
        fg=C["text_title"],
    ).pack(side="left")
    meses = (
        "enero", "febrero", "marzo", "abril", "mayo", "junio",
        "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
    )
    ahora = datetime.now()
    fecha_hoy = f"{ahora.day} de {meses[ahora.month - 1]} de {ahora.year}"
    tk.Label(
        tit,
        text=fecha_hoy,
        font=("Segoe UI", 11),
        bg=C["bg_page"],
        fg=C["text_sub"],
    ).pack(side="right", pady=(6, 0))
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
            "total": total,
            "gestacion": gestacion,
            "saludables": saludables,
            "criticos": criticos,
            "tratamiento": tratamiento,
            "prod_hoy": prod_hoy,
            "hembras_c": hembras_c,
            "total_crias": total_crias,
            "machos": machos,
            "hembras": hembras,
        }

    datos = obtener_datos()
    tarjetas_valores = {}

    # Crea las tarjetas métricas con borde izquierdo de color
    def crear_tarjeta(parent, titulo, valor_inicial, subtitulo, color, emoji):
        card = tk.Frame(
            parent,
            bg=C["bg_card"],
            highlightbackground=C["border"],
            highlightthickness=1,
            bd=0,
        )
        card.pack(side="left", fill="both", expand=True, padx=6, pady=4)
        border = tk.Frame(card, bg=color, width=6)
        border.pack(side="left", fill="y")
        inner = tk.Frame(card, bg=C["bg_card"], padx=16, pady=14)
        inner.pack(side="left", fill="both", expand=True)
        top = tk.Frame(inner, bg=C["bg_card"])
        top.pack(fill="x")
        tk.Label(top, text=emoji, font=("Segoe UI", 18), bg=C["bg_card"]).pack(side="right")
        tk.Label(
            top,
            text=titulo,
            font=("Segoe UI", 9),
            bg=C["bg_card"],
            fg=C["text_sub"],
        ).pack(anchor="w")
        valor_label = tk.Label(
            inner,
            text=str(valor_inicial),
            font=("Segoe UI", 28, "bold"),
            bg=C["bg_card"],
            fg=color,
        )
        valor_label.pack(anchor="w", pady=(6, 2))
        tk.Label(
            inner,
            text=subtitulo,
            font=("Segoe UI", 8),
            bg=C["bg_card"],
            fg=C["text_sub"],
        ).pack(anchor="w")
        return valor_label

    # Primera fila de tarjetas
    tarjetas_frame = tk.Frame(sf, bg=C["bg_page"])
    tarjetas_frame.pack(fill="x", padx=20, pady=10)
    row1 = tk.Frame(tarjetas_frame, bg=C["bg_page"])
    row1.pack(fill="x", pady=2)
    tarjetas_valores["total"] = crear_tarjeta(
        row1, "Total Animales", datos["total"], "en el hato", C["metric_blue"], "🐄"
    )
    tarjetas_valores["gestacion"] = crear_tarjeta(
        row1,
        "En Gestación",
        datos["gestacion"],
        "hembras preñadas",
        C["metric_purple"],
        "🐮",
    )
    tarjetas_valores["saludables"] = crear_tarjeta(
        row1, "Saludables", datos["saludables"], "sin problemas", C["accent"], "✅"
    )
    tarjetas_valores["alertas"] = crear_tarjeta(
        row1,
        "Alertas Activas",
        datos["criticos"] + datos["tratamiento"],
        "crítico + tratamiento",
        C["metric_red"],
        "⚠️",
    )

    # Segunda fila de tarjetas
    row2 = tk.Frame(tarjetas_frame, bg=C["bg_page"])
    row2.pack(fill="x", pady=2)
    tarjetas_valores["prod_hoy"] = crear_tarjeta(
        row2,
        "Producción Hoy",
        f"{datos['prod_hoy']:.1f} L",
        "litros registrados hoy",
        C["metric_teal"],
        "🥛",
    )
    tarjetas_valores["hembras_c"] = crear_tarjeta(
        row2,
        "Hembras con Crías",
        datos["hembras_c"],
        f"{datos['total_crias']} crías en total",
        C["metric_orange"],
        "🐄",
    )
    tarjetas_valores["tratamiento"] = crear_tarjeta(
        row2,
        "En Tratamiento",
        datos["tratamiento"],
        "bajo atención médica",
        C["metric_red"],
        "💊",
    )
    tarjetas_valores["machos_hembras"] = crear_tarjeta(
        row2,
        "Machos / Hembras",
        f"{datos['machos']}/{datos['hembras']}",
        "distribución del hato",
        C["metric_neutral"],
        "⚖️",
    )

    # --- Sección: Registro de producción por animal ---
    prod_frame = tk.Frame(
        sf,
        bg=C["bg_card"],
        highlightbackground=C["border"],
        highlightthickness=1,
        bd=0,
    )
    prod_frame.pack(fill="x", padx=20, pady=10)
    prod_inner = tk.Frame(prod_frame, bg=C["bg_card"], padx=20, pady=16)
    prod_inner.pack(fill="x")
    tk.Label(
        prod_inner,
        text="🥛  REGISTRO DE PRODUCCIÓN POR ANIMAL",
        font=("Segoe UI", 12, "bold"),
        bg=C["bg_card"],
        fg=C["text_title"],
    ).pack(anchor="w", pady=(0, 12))

    hembras = basededatos.obtener_hembras()
    if not hembras:
        hembras = [("No hay hembras", 0)]
    form_frame = tk.Frame(prod_inner, bg=C["bg_card"])
    form_frame.pack(fill="x", pady=(0, 8))
    form_frame.columnconfigure(0, weight=2)
    form_frame.columnconfigure(1, weight=1)
    form_frame.columnconfigure(2, weight=3)
    tk.Label(
        form_frame,
        text="Animal:",
        font=("Segoe UI", 10),
        bg=C["bg_card"],
        fg=C["text_sub"],
    ).grid(row=0, column=0, sticky="w", padx=(0, 12))
    tk.Label(
        form_frame,
        text="Litros *:",
        font=("Segoe UI", 10),
        bg=C["bg_card"],
        fg=C["text_sub"],
    ).grid(row=0, column=1, sticky="w", padx=(0, 12))
    tk.Label(
        form_frame,
        text="Notas:",
        font=("Segoe UI", 10),
        bg=C["bg_card"],
        fg=C["text_sub"],
    ).grid(row=0, column=2, sticky="w")
    combo_animal = ttk.Combobox(
        form_frame,
        values=[f"{a[1]} (ID:{a[0]})" for a in hembras],
        font=FONT_VALUE,
        state="readonly",
        style="Modern.TCombobox",
    )
    combo_animal.grid(row=1, column=0, sticky="ew", padx=(0, 12), pady=(4, 0))
    if hembras and hembras[0][0] != 0:
        combo_animal.current(0)

    ent_litros = tk.Entry(
        form_frame,
        font=("Segoe UI", 12),
        bg=C["bg_input"],
        fg=C["text_title"],
        relief="flat",
        highlightbackground=C["border"],
        highlightthickness=1,
    )
    ent_litros.grid(row=1, column=1, sticky="ew", padx=(0, 12), pady=(4, 0), ipady=5)
    ent_notas = tk.Entry(
        form_frame,
        font=("Segoe UI", 11),
        bg=C["bg_input"],
        fg=C["text_title"],
        relief="flat",
        highlightbackground=C["border"],
        highlightthickness=1,
    )
    ent_notas.grid(row=1, column=2, sticky="ew", pady=(4, 0), ipady=5)
    placeholder_notas = "Ej: Ordeño de la mañana"
    notas_modificadas = {"valor": False}

    def mostrar_placeholder_notas(event=None):
        if not ent_notas.get():
            ent_notas.insert(0, placeholder_notas)
            ent_notas.config(fg=C["text_sub"])

    def limpiar_placeholder_notas(event=None):
        if ent_notas.get() == placeholder_notas:
            ent_notas.delete(0, tk.END)
            ent_notas.config(fg=C["text_title"])

    def marcar_nota_modificada(event=None):
        if ent_notas.get() != placeholder_notas:
            notas_modificadas["valor"] = True
            ent_notas.config(fg=C["text_title"])

    ent_notas.insert(0, placeholder_notas)
    ent_notas.config(fg=C["text_sub"])
    ent_notas.bind("<FocusIn>", limpiar_placeholder_notas)
    ent_notas.bind("<FocusOut>", mostrar_placeholder_notas)
    ent_notas.bind("<Key>", marcar_nota_modificada)

    acciones_frame = tk.Frame(prod_inner, bg=C["bg_card"])
    acciones_frame.pack(fill="x", pady=(0, 8))
    btn_guardar = tk.Button(
        acciones_frame,
        text="💾  Registrar Producción",
        font=("Segoe UI", 10, "bold"),
        bg=C["accent"],
        fg=C["accent_fg"],
        relief="flat",
        cursor="hand2",
        activebackground=C["accent_hover"],
        bd=0,
    )
    btn_guardar.pack(side="right", ipady=7, ipadx=14)

    # Tabla de últimos registros de producción
    tabla_frame = tk.Frame(prod_inner, bg=C["bg_card"])
    tabla_frame.pack(fill="x", pady=(10, 0))
    tk.Label(
        tabla_frame,
        text="📋  ÚLTIMOS REGISTROS",
        font=("Segoe UI", 10, "bold"),
        bg=C["bg_card"],
        fg=C["text_sub"],
    ).pack(anchor="w", pady=(0, 6))
    columnas = ("Arete", "Fecha", "Litros", "Notas")
    tabla_registros = ttk.Treeview(tabla_frame, columns=columnas, show="headings", height=5)
    for col in columnas:
        tabla_registros.heading(col, text=col)
        tabla_registros.column(col, width=100 if col != "Notas" else 200, anchor="center")
    tabla_registros.pack(fill="x")

    btn_eliminar = tk.Button(
        tabla_frame,
        text="🗑️  Eliminar registro seleccionado",
        font=("Segoe UI", 9),
        bg="#e74c3c",
        fg="white",
        relief="flat",
        cursor="hand2",
        activebackground="#c0392b",
        bd=0,
    )
    btn_eliminar.pack(anchor="e", pady=(8, 0), ipady=5, ipadx=10)

    # --- Alertas veterinarias ---
    alert_frame = tk.Frame(
        sf,
        bg=C["bg_card"],
        highlightbackground=C["danger_fg"],
        highlightthickness=1,
        bd=0,
    )
    alert_frame.pack(fill="x", padx=20, pady=10)
    tk.Label(
        alert_frame,
        text="⚠️   ALERTAS DE ATENCIÓN VETERINARIA",
        font=("Segoe UI", 11, "bold"),
        bg=C["danger_fg"],
        fg="white",
        pady=10,
    ).pack(fill="x")
    alertas_container = tk.Frame(alert_frame, bg=C["bg_card"])
    alertas_container.pack(fill="x", padx=10, pady=6)

    # --- Hembras con crías ---
    crias_frame = tk.Frame(
        sf,
        bg=C["bg_card"],
        highlightbackground=C["crias_accent"],
        highlightthickness=1,
        bd=0,
    )
    crias_frame.pack(fill="x", padx=20, pady=10)
    tk.Label(
        crias_frame,
        text="🐮   HEMBRAS CON CRÍAS",
        font=("Segoe UI", 11, "bold"),
        bg=C["crias_header"],
        fg=C["crias_header_fg"],
        pady=10,
    ).pack(fill="x")
    crias_container = tk.Frame(crias_frame, bg=C["bg_card"])
    crias_container.pack(fill="x", padx=10, pady=6)

    # --- Funciones de actualización dinámica ---
    def abrir_hoja_desde_resumen(arete):
        """Abre Hoja Clínica para el arete seleccionado desde el resumen."""
        if abrir_hoja_clinica:
            abrir_hoja_clinica(arete)
            return
        # Alternativa para usos independientes del módulo de resumen.
        from modulos.hoja_clinica import mostrar_hoja_clinica
        mostrar_hoja_clinica(
            contenedor,
            filtro_arete=arete,
            abrir_detalle=True,
        )

    def vincular_doble_clic_widget(widget, arete):
        """Asocia el doble clic al widget y a sus etiquetas internas."""
        widget.bind("<Double-Button-1>", lambda event: abrir_hoja_desde_resumen(arete))
        for hijo in widget.winfo_children():
            vincular_doble_clic_widget(hijo, arete)

    def abrir_hoja_desde_registro(event=None):
        seleccion = tabla_registros.selection()
        if not seleccion:
            return
        valores = tabla_registros.item(seleccion[0], "values")
        if valores:
            abrir_hoja_desde_resumen(str(valores[0]))

    tabla_registros.bind("<Double-Button-1>", abrir_hoja_desde_registro)

    def refrescar_tarjetas():
        d = obtener_datos()
        tarjetas_valores["total"].config(text=str(d["total"]))
        tarjetas_valores["gestacion"].config(text=str(d["gestacion"]))
        tarjetas_valores["saludables"].config(text=str(d["saludables"]))
        tarjetas_valores["alertas"].config(text=str(d["criticos"] + d["tratamiento"]))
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
            tk.Label(
                alertas_container,
                text="✅  Todo el hato está en buen estado.",
                font=FONT_VALUE,
                bg=C["bg_card"],
                fg=C["accent"],
                pady=8,
            ).pack()
        else:
            for a in animales:
                arete, raza, estado, sexo, crias = a
                gestacion = (
                    "En gestación"
                    if sexo == "Hembra"
                    and estado
                    and estado.lower() in ("gestación", "gestacion")
                    else "No gestante"
                )
                es_critico = estado in ("Crítico", "Critico")
                color_pill = C["danger_fg"] if es_critico else "#c0392b"
                bg_row = C.get("pill_red_bg", C["bg_input"]) if es_critico else C.get("pill_amber_bg", C["bg_input"])
                r = tk.Frame(
                    alertas_container,
                    bg=bg_row,
                    highlightbackground=C["border"],
                    highlightthickness=1,
                )
                r.pack(fill="x", pady=3)
                inner_r = tk.Frame(r, bg=bg_row, padx=12, pady=6)
                inner_r.pack(fill="x")
                info_animal = f"🐄  Arete: {arete}  ({raza})  · {sexo}"
                if sexo == "Hembra":
                    info_animal += f"  · {gestacion}"
                tk.Label(
                    inner_r,
                    text=info_animal,
                    font=("Segoe UI", 10, "bold"),
                    bg=bg_row,
                    fg=C["text_title"],
                ).pack(side="left")
                tk.Label(
                    inner_r,
                    text=estado,
                    font=("Segoe UI", 9, "bold"),
                    bg=color_pill,
                    fg="white",
                    padx=8,
                    pady=2,
                ).pack(side="right")
                vincular_doble_clic_widget(r, str(arete))

    def cargar_hembras_crias():
        for w in crias_container.winfo_children():
            w.destroy()
        hembras_lista = basededatos.obtener_hembras_con_crias()
        if not hembras_lista:
            tk.Label(
                crias_container,
                text="Sin hembras con crías registradas.",
                font=FONT_VALUE,
                bg=C["bg_card"],
                fg=C["text_sub"],
                pady=8,
            ).pack()
        else:
            hdr = tk.Frame(crias_container, bg=C["bg_page"])
            hdr.pack(fill="x", pady=(0, 4))
            encabezados = [
                ("Arete", 12),
                ("Raza", 16),
                ("Crías", 8),
                ("Estado", 12),
                ("Gestación", 16),
            ]
            anchos = [18, 96, 128, 64, 96, 128]
            for indice, ancho in enumerate(anchos):
                hdr.grid_columnconfigure(
                    indice,
                    minsize=ancho,
                    uniform="crias-columnas",
                )
            for indice, (col, w) in enumerate(encabezados, start=1):
                tk.Label(
                    hdr,
                    text=col.upper(),
                    font=("Segoe UI", 8, "bold"),
                    bg=C["bg_page"],
                    fg=C["text_sub"],
                    width=w,
                    anchor="w",
                ).grid(row=0, column=indice, sticky="w")
            for a in hembras_lista:
                arete, raza, n_crias, estado = a
                r = tk.Frame(
                    crias_container,
                    bg=C["crias_bg"],
                    highlightbackground=C["crias_accent"],
                    highlightthickness=1,
                )
                r.pack(fill="x", pady=2)
                inner_r = tk.Frame(r, bg=C["crias_bg"], padx=10, pady=6)
                inner_r.pack(fill="x")
                for indice, ancho in enumerate(anchos):
                    inner_r.grid_columnconfigure(
                        indice,
                        minsize=ancho,
                        uniform="crias-columnas",
                    )
                tk.Frame(
                    inner_r,
                    bg=C["crias_accent"],
                    width=3,
                    height=24,
                ).grid(row=0, column=0, sticky="ns", padx=(0, 10))
                estado_gestacion = (
                    "En gestación"
                    if estado and estado.lower() in ("gestación", "gestacion")
                    else "No gestante"
                )
                valores_columna = [
                    (arete, 12),
                    (raza or "—", 16),
                    (str(n_crias), 8),
                    (estado, 12),
                    (estado_gestacion, 16),
                ]
                for indice, (val, width) in enumerate(valores_columna, start=1):
                    tk.Label(
                        inner_r,
                        text=val,
                        font=FONT_VALUE,
                        width=width,
                        bg=C["crias_bg"],
                        fg=C["text_title"],
                        anchor="w",
                    ).grid(row=0, column=indice, sticky="w")
                vincular_doble_clic_widget(r, str(arete))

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
        except ValueError:
            messagebox.showwarning("Atención", "Litros debe ser un número positivo.")
            return
        notas = ent_notas.get().strip()
        if notas == placeholder_notas or not notas_modificadas["valor"]:
            notas = ""
        if basededatos.registrar_produccion_animal(id_animal, litros, notas):
            messagebox.showinfo("Éxito", "Producción registrada.")
            ent_litros.delete(0, tk.END)
            ent_notas.delete(0, tk.END)
            notas_modificadas["valor"] = False
            ent_notas.insert(0, placeholder_notas)
            ent_notas.config(fg=C["text_sub"])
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
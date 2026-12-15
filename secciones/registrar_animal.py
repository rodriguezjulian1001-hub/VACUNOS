from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import basededatos
from ui.estilos import (
    C, FONT_TITLE, FONT_VALUE, boton_primario, campo_label, card,
    combo_moderno, entrada_moderna, pill_label, texto_moderno, tipo_a_color,
)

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

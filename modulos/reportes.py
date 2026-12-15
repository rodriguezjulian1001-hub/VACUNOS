"""Módulo de reportes y estadísticas del hato en VACUNOS.

Consulta datos desde SQLite con Pandas, genera gráficas de vista previa con
Matplotlib respetando las secciones seleccionadas y exporta informes en PDF.
"""

from datetime import datetime
from itertools import cycle
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd

import basededatos
from interfaz.estilos import C, FONT_VALUE, boton_primario, card


def recopilar_datos_reporte(inventario=True, historial=True, produccion=True, graficas=True):
    """Obtiene los DataFrames desde la BD según las secciones solicitadas."""
    datos = {}
    conn = basededatos.obtener_conexion()
    try:
        if inventario:
            datos["inventario"] = pd.read_sql_query(
                "SELECT id, arete, raza, sexo, estado, crias, fecha_ingreso FROM animales ORDER BY id",
                conn,
            )
        if historial:
            datos["historial"] = pd.read_sql_query(
                """
                SELECT e.id, a.arete, e.tipo, e.descripcion, e.fecha, e.costo, e.dias_retiro, e.recordatorio
                FROM eventos_salud e
                JOIN animales a ON e.animal_id = a.id
                ORDER BY e.fecha DESC
                """,
                conn,
            )
        if produccion:
            datos["produccion"] = pd.read_sql_query(
                """
                SELECT a.arete, p.fecha, p.litros, p.notas
                FROM produccion_leche_animal p
                JOIN animales a ON p.animal_id = a.id
                ORDER BY p.fecha DESC
                """,
                conn,
            )

        if graficas:
            datos["estado_dist"] = pd.read_sql_query(
                "SELECT estado, COUNT(*) AS cantidad FROM animales GROUP BY estado",
                conn,
            )
            datos["prod_30"] = pd.read_sql_query(
                """
                SELECT fecha, SUM(litros) AS total
                FROM produccion_leche_animal
                WHERE fecha >= date('now', 'localtime', '-30 days')
                GROUP BY fecha
                ORDER BY fecha
                """,
                conn,
            )
            datos["tipos_eventos"] = pd.read_sql_query(
                "SELECT tipo, COUNT(*) AS cantidad FROM eventos_salud GROUP BY tipo",
                conn,
            )
    finally:
        conn.close()

    return datos


def _fig_estado(df_est):
    """Construye la figura de distribución del hato por estado."""
    fig, ax = plt.subplots(figsize=(6, 4))
    fig.patch.set_facecolor(C["bg_card"])
    ax.set_facecolor(C["bg_card"])

    if df_est is not None and not df_est.empty:
        valores = df_est["cantidad"].values
        etiquetas = df_est["estado"].values
        paleta_base = ["#27ae60", "#3498db", "#f39c12", "#e74c3c", "#9b59b6", "#16a085"]
        ciclo_colores = cycle(paleta_base)
        colores = [next(ciclo_colores) for _ in valores]

        ax.pie(
            valores,
            labels=etiquetas,
            autopct="%1.1f%%",
            startangle=90,
            colors=colores,
            textprops={"color": C["text_title"]},
        )
        ax.set_title("Animales por estado", color=C["text_title"])
    else:
        ax.text(0.5, 0.5, "Sin datos", ha="center", va="center", color=C["text_sub"])
        ax.set_axis_off()

    fig.tight_layout()
    return fig


def _fig_produccion_30(df_prod):
    """Construye la figura de producción de leche de los últimos 30 días."""
    fig, ax = plt.subplots(figsize=(6, 3))
    fig.patch.set_facecolor(C["bg_card"])
    ax.set_facecolor(C["bg_input"])

    if df_prod is not None and not df_prod.empty:
        ax.plot(df_prod["fecha"], df_prod["total"], marker="o", color=C["accent"], linewidth=2)
        ax.fill_between(df_prod["fecha"], df_prod["total"], alpha=0.3, color=C["accent"])
        ax.set_ylabel("Litros", color=C["text_sub"])
        ax.tick_params(axis="x", rotation=45, colors=C["text_sub"])
        ax.tick_params(axis="y", colors=C["text_sub"])
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["left", "bottom"]].set_color(C["border"])
        ax.grid(True, linestyle="--", alpha=0.5, color=C["border"])
    else:
        ax.text(0.5, 0.5, "Sin datos de producción", ha="center", va="center", color=C["text_sub"])
        ax.set_axis_off()

    fig.tight_layout()
    return fig


def _fig_tipos_eventos(df_tipos):
    """Construye la figura de distribución de eventos médicos por tipo."""
    fig, ax = plt.subplots(figsize=(6, 4))
    fig.patch.set_facecolor(C["bg_card"])
    ax.set_facecolor(C["bg_card"])

    if df_tipos is not None and not df_tipos.empty:
        valores = df_tipos["cantidad"].values
        etiquetas = df_tipos["tipo"].values
        cmap = plt.get_cmap("Paired")
        colores = [cmap(i % cmap.N) for i in range(len(valores))]

        ax.pie(
            valores,
            labels=etiquetas,
            autopct="%1.1f%%",
            startangle=90,
            colors=colores,
            textprops={"color": C["text_title"]},
        )
        ax.set_title("Distribución de eventos", color=C["text_title"])
    else:
        ax.text(0.5, 0.5, "Sin eventos registrados", ha="center", va="center", color=C["text_sub"])
        ax.set_axis_off()

    fig.tight_layout()
    return fig


def generar_vista_previa(
    parent_frame,
    inventario=True,
    historial=True,
    produccion=True,
    graficas=True,
):
    """Muestra las gráficas en el panel de vista previa según los filtros activos."""
    datos = recopilar_datos_reporte(
        inventario=inventario,
        historial=historial,
        produccion=produccion,
        graficas=graficas,
    )
    for w in parent_frame.winfo_children():
        w.destroy()

    if not graficas:
        tk.Label(
            parent_frame,
            text="La vista previa gráfica está desactivada en la selección actual.",
            font=("Segoe UI", 10),
            bg=C["bg_card"],
            fg=C["text_sub"],
            pady=24,
        ).pack()
        return

    tk.Label(
        parent_frame,
        text="Distribución del hato por estado",
        font=("Segoe UI", 10, "bold"),
        bg=C["bg_card"],
        fg=C["text_title"],
    ).pack(anchor="w", pady=(10, 5))
    fig1 = _fig_estado(datos.get("estado_dist"))
    canvas1 = FigureCanvasTkAgg(fig1, master=parent_frame)
    canvas1.draw()
    canvas1.get_tk_widget().pack(pady=5, fill="x", padx=10)

    if produccion:
        tk.Label(
            parent_frame,
            text="Producción de leche (últimos 30 días)",
            font=("Segoe UI", 10, "bold"),
            bg=C["bg_card"],
            fg=C["text_title"],
        ).pack(anchor="w", pady=(20, 5))
        fig2 = _fig_produccion_30(datos.get("prod_30"))
        canvas2 = FigureCanvasTkAgg(fig2, master=parent_frame)
        canvas2.draw()
        canvas2.get_tk_widget().pack(pady=5, fill="x", padx=10)

    if historial:
        tk.Label(
            parent_frame,
            text="Eventos médicos por tipo",
            font=("Segoe UI", 10, "bold"),
            bg=C["bg_card"],
            fg=C["text_title"],
        ).pack(anchor="w", pady=(20, 5))
        fig3 = _fig_tipos_eventos(datos.get("tipos_eventos"))
        canvas3 = FigureCanvasTkAgg(fig3, master=parent_frame)
        canvas3.draw()
        canvas3.get_tk_widget().pack(pady=5, fill="x", padx=10)


def _agregar_pagina_tabla(pdf, titulo, df, filas_por_pagina=35):
    """Agrega una o varias páginas de reporte con el contenido tabular de un DataFrame."""
    if df is None or df.empty:
        fig, ax = plt.subplots(figsize=(8.5, 11))
        fig.patch.set_facecolor("white")
        ax.axis("off")
        ax.set_title(titulo, fontsize=14, fontweight="bold", pad=20, loc="left")
        ax.text(0.05, 0.9, "No hay registros disponibles para esta sección.", fontsize=11)
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)
        return

    df_limpio = df.fillna("")
    total_filas = len(df_limpio)
    total_paginas = (total_filas + filas_por_pagina - 1) // filas_por_pagina

    for num_pagina in range(total_paginas):
        inicio = num_pagina * filas_por_pagina
        fin = inicio + filas_por_pagina
        df_bloque = df_limpio.iloc[inicio:fin]

        titulo_pagina = (
            titulo if total_paginas == 1 else f"{titulo} (Página {num_pagina + 1}/{total_paginas})"
        )
        fig, ax = plt.subplots(figsize=(8.5, 11))
        fig.patch.set_facecolor("white")
        ax.axis("off")
        ax.set_title(titulo_pagina, fontsize=14, fontweight="bold", pad=20, loc="left")

        tabla = ax.table(
            cellText=df_bloque.values,
            colLabels=df_bloque.columns,
            loc="upper left",
            cellLoc="center",
        )
        tabla.auto_set_font_size(False)
        tabla.set_fontsize(8)
        tabla.scale(1, 1.3)
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)


def exportar_pdf(datos, ruta_archivo=None):
    """Genera un archivo PDF con tablas y gráficos usando Matplotlib."""
    if not datos:
        messagebox.showwarning("Sin datos", "No hay información disponible para exportar.")
        return None

    if not ruta_archivo:
        nombre_defecto = f"reporte_vacunos_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
        ruta_archivo = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("Archivo PDF", "*.pdf")],
            initialfile=nombre_defecto,
            title="Guardar reporte de VACUNOS",
        )
        if not ruta_archivo:
            return None

    figuras_a_cerrar = []
    try:
        with PdfPages(ruta_archivo) as pdf:
            if "inventario" in datos:
                _agregar_pagina_tabla(pdf, "VACUNOS — Inventario de Ganado", datos["inventario"])
            if "historial" in datos:
                _agregar_pagina_tabla(pdf, "VACUNOS — Historial Médico", datos["historial"])
            if "produccion" in datos:
                _agregar_pagina_tabla(pdf, "VACUNOS — Producción Lechera", datos["produccion"])

            if "estado_dist" in datos:
                f1 = _fig_estado(datos["estado_dist"])
                figuras_a_cerrar.append(f1)
                pdf.savefig(f1, bbox_inches="tight")

            if "prod_30" in datos:
                f2 = _fig_produccion_30(datos["prod_30"])
                figuras_a_cerrar.append(f2)
                pdf.savefig(f2, bbox_inches="tight")

            if "tipos_eventos" in datos:
                f3 = _fig_tipos_eventos(datos["tipos_eventos"])
                figuras_a_cerrar.append(f3)
                pdf.savefig(f3, bbox_inches="tight")

        messagebox.showinfo("Reporte generado", f"El PDF se guardó correctamente en:\n{ruta_archivo}")
        return ruta_archivo
    except Exception as error:
        messagebox.showerror("Error al exportar", f"No se pudo generar el PDF:\n{error}")
        return None
    finally:
        for fig in figuras_a_cerrar:
            plt.close(fig)


def mostrar_reportes(contenedor):
    for widget in contenedor.winfo_children():
        widget.destroy()

    pagina = tk.Frame(contenedor, bg=C["bg_page"])
    pagina.pack(fill="both", expand=True)
    tk.Label(
        pagina,
        text="Reportes",
        font=("Segoe UI", 18, "bold"),
        bg=C["bg_page"],
        fg=C["text_title"],
    ).pack(anchor="w", pady=(8, 12))

    cuerpo = tk.Frame(pagina, bg=C["bg_page"])
    cuerpo.pack(fill="both", expand=True)

    opciones_frame = card(cuerpo, padx=16, pady=14)
    opciones_frame.pack(side="left", fill="y", padx=(0, 12))
    tk.Label(
        opciones_frame,
        text="Contenido del reporte",
        font=("Segoe UI", 11, "bold"),
        bg=C["bg_card"],
        fg=C["text_title"],
    ).pack(anchor="w", pady=(0, 8))

    variables = {
        "inventario": tk.BooleanVar(value=True),
        "historial": tk.BooleanVar(value=True),
        "produccion": tk.BooleanVar(value=True),
        "graficas": tk.BooleanVar(value=True),
    }
    etiquetas = (
        ("inventario", "Inventario de ganado"),
        ("historial", "Historial clínico"),
        ("produccion", "Producción de leche"),
        ("graficas", "Gráficas de resumen"),
    )
    for clave, etiqueta in etiquetas:
        tk.Checkbutton(
            opciones_frame,
            text=etiqueta,
            variable=variables[clave],
            bg=C["bg_card"],
            fg=C["text_title"],
            activebackground=C["bg_card"],
            selectcolor=C["bg_input"],
            font=FONT_VALUE,
            anchor="w",
        ).pack(fill="x", pady=3)

    vista_card = card(cuerpo, padx=12, pady=10)
    vista_card.pack(side="right", fill="both", expand=True)
    tk.Label(
        vista_card,
        text="Vista previa",
        font=("Segoe UI", 11, "bold"),
        bg=C["bg_card"],
        fg=C["text_title"],
    ).pack(anchor="w", pady=(0, 8))

    vista_canvas = tk.Canvas(vista_card, bg=C["bg_card"], highlightthickness=0)
    vista_scroll = ttk.Scrollbar(vista_card, orient="vertical", command=vista_canvas.yview)
    vista_frame = tk.Frame(vista_canvas, bg=C["bg_card"])
    vista_window = vista_canvas.create_window((0, 0), window=vista_frame, anchor="nw")
    vista_canvas.configure(yscrollcommand=vista_scroll.set)
    vista_scroll.pack(side="right", fill="y")
    vista_canvas.pack(side="left", fill="both", expand=True)
    vista_canvas.bind(
        "<Configure>",
        lambda event: vista_canvas.itemconfigure(vista_window, width=event.width),
    )
    vista_frame.bind(
        "<Configure>",
        lambda event: vista_canvas.configure(scrollregion=vista_canvas.bbox("all")),
    )

    def opciones_seleccionadas():
        return {nombre: variable.get() for nombre, variable in variables.items()}

    def actualizar_vista():
        generar_vista_previa(vista_frame, **opciones_seleccionadas())

    def generar_reporte():
        datos = recopilar_datos_reporte(**opciones_seleccionadas())
        exportar_pdf(datos)

    botones = tk.Frame(opciones_frame, bg=C["bg_card"])
    botones.pack(fill="x", pady=(12, 0))
    tk.Button(
        botones,
        text="Actualizar vista previa",
        font=FONT_VALUE,
        bg=C["bg_input"],
        fg=C["text_title"],
        relief="flat",
        command=actualizar_vista,
    ).pack(fill="x", pady=(0, 8), ipady=7)
    boton_primario(botones, "Exportar PDF", generar_reporte)

    actualizar_vista()
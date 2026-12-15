from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import basededatos
from ui.estilos import C, FONT_BTN, FONT_VALUE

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

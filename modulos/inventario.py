"""Vista de inventario de ganado en VACUNOS.

Muestra los animales registrados en una tabla con búsqueda en tiempo real por
arete y permite eliminar un animal junto con sus registros asociados.
"""
import tkinter as tk
from tkinter import messagebox, ttk


import basededatos
from interfaz.estilos import C, FONT_TITLE, FONT_VALUE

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
    ent_buscar = tk.Entry(busqueda_frame, font=FONT_VALUE, bg=C["bg_input"], fg=C["text_title"],
                          relief="flat", highlightbackground=C["border"], highlightthickness=1)
    ent_buscar.pack(side="left", fill="x", expand=True, padx=10, ipady=6)

    # Tabla y scrollbar
    tabla_frame = tk.Frame(main_frame, bg=C["bg_page"])
    tabla_frame.pack(fill="both", expand=True, padx=(10, 0))

    columnas = ("ID", "Arete", "Raza", "Sexo", "Estado", "Crias", "Ingreso")
    tabla = ttk.Treeview(tabla_frame, columns=columnas, show="headings", height=18)
    style = ttk.Style()
    style.configure(
        "Treeview",
        font=FONT_VALUE,
        rowheight=28,
        background=C["bg_card"],
        fieldbackground=C["bg_card"],
        foreground=C["text_title"],
    )
    style.map(
        "Treeview",
        background=[("selected", C["header_mid"])],
        foreground=[("selected", C["text_white"])],
    )
    style.configure(
        "Treeview.Heading",
        font=FONT_TITLE,
        background=C["bg_input"],
        foreground=C["text_title"],
        relief="flat",
    )
    for col in columnas:
        tabla.heading(col, text=col)
        tabla.column(col, width=110, anchor="center")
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
        """Llena la tabla con los animales registrados."""
        for i in tabla.get_children():
            tabla.delete(i)
        try:
            animales = basededatos.obtener_todos_los_animales(filtro)
            for row in animales:
                tabla.insert("", "end", values=row)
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

    cargar_datos_tabla()
    return tabla

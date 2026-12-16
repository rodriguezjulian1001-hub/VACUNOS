"""Configura el ícono, el fondo
y la barra lateral de navegación, y conecta las vistas de la aplicación.
"""
import os
import tkinter as tk

import basededatos
from interfaz.estilos import C
from interfaz.fondo import poner_fondo_ventana
from modulos.configuracion import (
    aplicar_tema,
    cargar_preferencias,
    mostrar_configuracion,
)
from modulos.registrar_animal import abrir_formulario
from modulos.resumen import mostrar_resumen
from modulos.inventario import mostrar_inventario
from modulos.hoja_clinica import mostrar_hoja_clinica
from modulos.reportes import mostrar_reportes


def menu():
    aplicar_tema(cargar_preferencias()["tema"])
    basededatos.crear_tablas()
    ventana = tk.Tk()
    ventana.withdraw()
    # Icono de VACUNOS.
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

    # Imagen de logo lateral Vacunos.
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

    # Títulos barra lateral.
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

    botones_menu = []

    def seleccionar_boton(btn_activo):
        """Resalta la opción activa y restaura el aspecto de las demás."""
        for btn in botones_menu:
            btn.config(
                bg=C["sidebar_btn"],
                fg="white",
                activebackground=C["accent"],
            )
        btn_activo.config(
            bg=C.get("sidebar_btn_active", C["accent"]),
            fg=C.get("sidebar_btn_active_fg", "white"),
            activebackground=C.get("sidebar_btn_active", C["accent"]),
        )

    def crear_accion(texto, vista):
        def ejecutar():
            seleccionar_boton(btn)
            vista()
        btn = crear_boton_menu(texto, ejecutar)
        botones_menu.append(btn)
        return btn

    btn = crear_accion(
        "📊  Resumen General",
        lambda: mostrar_resumen(area_trabajo),
    )
    crear_accion("🐄  Inventario de Ganado", lambda: mostrar_inventario(area_trabajo))
    btn_hoja = crear_accion("🩺  Hoja Clínica", lambda: mostrar_hoja_clinica(area_trabajo))
    crear_accion(
        "➕  Registrar Animal",
        lambda: abrir_formulario(mostrar_inventario(area_trabajo)),
    )
    crear_accion("📂  Reportes (PDF)", lambda: mostrar_reportes(area_trabajo))
    crear_accion("⚙️  Configuración", lambda: mostrar_configuracion(area_trabajo))

    def abrir_hoja_desde_resumen(arete):
        seleccionar_boton(btn_hoja)
        mostrar_hoja_clinica(
            area_trabajo,
            filtro_arete=arete,
            abrir_detalle=True,
        )

    mostrar_resumen(area_trabajo, abrir_hoja_desde_resumen)
    seleccionar_boton(btn)
    ventana.deiconify()
    ventana.mainloop()


if __name__ == "__main__":
    menu()
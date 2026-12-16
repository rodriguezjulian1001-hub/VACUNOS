"""
Carga la imagen de fondo desde la carpeta img, aplica desenfoque
y mezcla el color de página activo, ajustándose al tamaño de la ventana.
"""
import os
import tkinter as tk

from interfaz.estilos import C


def poner_fondo_ventana(ventana):
    ruta_fondo = os.path.join(os.path.dirname(os.path.dirname(__file__)), "img", "fondo.jpg")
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
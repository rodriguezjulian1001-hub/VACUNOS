# VACUNOS — Gestión Ganadera

Aplicación de escritorio para administrar el inventario del ganado, consultar su hoja clínica y registrar producción de leche.

## Funcionalidades

- Registrar animales y consultar el inventario.
- Mantener una hoja clínica independiente para cada animal, con eventos médicos, recordatorios, costos y gráficas.
- Consultar el resumen de producción y las alertas del hato.
- Crear vistas previas y exportar reportes en PDF.
- Elegir tema claro u oscuro desde Configuración.

## Requisitos

- Python 3 para Windows, con Tkinter/Tcl-Tk.
- Paquetes de Python: `pandas`, `matplotlib` y `Pillow`.

Instala los paquetes desde PowerShell:

```powershell
py -m pip install pandas matplotlib pillow
```

## Ejecución

Desde la carpeta del proyecto, ejecuta:

```powershell
py main.py
```

Ejecuta el comando desde la carpeta raíz del proyecto para que la base de datos se cree o se encuentre junto a `basededatos.py`.

## Estructura del proyecto

```text
VACUNOS/
├── main.py
├── basededatos.py
├── img/
│   ├── fondo.jpg
│   ├── ico.png
│   └── vacunos.png
├── interfaz/
│   ├── estilos.py
│   └── fondo.py
└── modulos/
    ├── configuracion.py
    ├── hoja_clinica.py
    ├── inventario.py
    ├── registrar_animal.py
    ├── reportes.py
    └── resumen.py
```

- `main.py` crea la ventana y conecta las secciones del menú.
- `modulos/` contiene el formulario de registro, inventario, hoja clínica, resumen, reportes y configuración.
- `interfaz/` contiene los estilos compartidos y la carga del fondo.
- `basededatos.py` administra la base de datos SQLite `vacunos_ganado.db`, que se crea al iniciar la aplicación si no existe.

## Configuración y notificaciones

El tema seleccionado se guarda en `%APPDATA%\VACUNOS\configuracion.json` y se aplica al volver a iniciar la aplicación. Las notificaciones al celular aún no están disponibles: requieren integrar un servicio externo de envío y sus permisos.

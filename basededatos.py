"""
Inicializa y migra las tablas de animales, producción lechera, eventos de
salud y catálogo de medicamentos, y centraliza las consultas y operaciones
de lectura, registro y eliminación.
"""
import sqlite3
from datetime import datetime

DB_NAME = "vacunos_ganado.db"

def obtener_conexion():
    """Devuelve una conexión a la base de datos SQLite."""
    return sqlite3.connect(DB_NAME)


def crear_tablas():
    """Crea todas las tablas necesarias si no existen."""
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    # Tabla principal de animales
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS animales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            arete TEXT NOT NULL,
            raza TEXT,
            sexo TEXT,
            estado TEXT,
            crias INTEGER DEFAULT 0,
            fecha_ingreso DATE DEFAULT (CURRENT_DATE)
        )
    """)

    # Agrega columnas nuevas si la tabla ya existía
    cursor.execute("PRAGMA table_info(animales)")
    columnas_animales = {row[1] for row in cursor.fetchall()}
    if 'produccion_diaria' not in columnas_animales:
        cursor.execute("ALTER TABLE animales ADD COLUMN produccion_diaria REAL DEFAULT 0")
    if 'peso' not in columnas_animales:
        cursor.execute("ALTER TABLE animales ADD COLUMN peso REAL DEFAULT 0")

    # Registro de producción por animal
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produccion_leche_animal (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            animal_id INTEGER NOT NULL,
            fecha DATE DEFAULT (datetime('now','localtime')),
            litros REAL NOT NULL,
            notas TEXT,
            FOREIGN KEY(animal_id) REFERENCES animales(id)
        )
    """)

    # Eventos médicos / sanitarios
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS eventos_salud (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            animal_id INTEGER,
            tipo TEXT,
            descripcion TEXT,
            fecha DATE DEFAULT (datetime('now','localtime')),
            costo REAL DEFAULT 0,
            dias_retiro INTEGER DEFAULT 0,
            recordatorio TEXT,
            FOREIGN KEY(animal_id) REFERENCES animales(id)
        )
    """)

    # Migración de columnas para eventos_salud
    cursor.execute("PRAGMA table_info(eventos_salud)")
    columnas_eventos = {row[1] for row in cursor.fetchall()}
    for col, sql in [
        ("costo", "ALTER TABLE eventos_salud ADD COLUMN costo REAL DEFAULT 0"),
        ("dias_retiro", "ALTER TABLE eventos_salud ADD COLUMN dias_retiro INTEGER DEFAULT 0"),
        ("recordatorio", "ALTER TABLE eventos_salud ADD COLUMN recordatorio TEXT")
    ]:
        if col not in columnas_eventos:
            cursor.execute(sql)

    # Catálogo de medicamentos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medicamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            tipo TEXT NOT NULL,
            descripcion TEXT,
            dias_retiro_ordeno INTEGER DEFAULT 0,
            dias_retiro_carne INTEGER DEFAULT 0,
            dosis_sugerida TEXT,
            nota TEXT,
            activo INTEGER DEFAULT 1
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM medicamentos")
    if cursor.fetchone()[0] == 0:
        medicamentos_iniciales = [
            ("IBR", "Vacuna", "Rinotraqueitis Infecciosa Bovina.", 21, 21, "2 ml", "Aplicar antes de monta", 1),
            ("BVD", "Vacuna", "Diarrea Viral Bovina.", 21, 21, "2 ml", "Refuerzo a las 3 semanas", 1),
            ("Leptospirosis", "Vacuna", "Previene abortos y mortinatos.", 28, 28, "2 ml", "Zonas húmedas", 1),
            ("Ivermectina", "Desparasitante", "Interno y externo.", 28, 14, "1 ml/50 kg", "", 1),
            ("Albendazol", "Desparasitante", "Fasciola y nematodos.", 14, 14, "1 ml/10 kg", "", 1),
            ("Oxitetraciclina", "Antibiótico", "Infecciones respiratorias.", 28, 28, "1 ml/10 kg", "Retiro largo", 1),
        ]
        cursor.executemany("""
            INSERT INTO medicamentos
              (nombre, tipo, descripcion, dias_retiro_ordeno, dias_retiro_carne,
               dosis_sugerida, nota, activo)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, medicamentos_iniciales)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produccion_leche (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha DATE DEFAULT (datetime('now','localtime')),
            litros REAL DEFAULT 0,
            notas TEXT
        )
    """)

    conexion.commit()
    conexion.close()
    print("¡Base de datos lista y tablas creadas!")

# Función para obtener el historial de eventos de salud de un animal específico
def obtener_historial_animal(animal_id):
    conn = obtener_conexion()
    cur = conn.cursor()
    cur.execute("SELECT tipo, descripcion, fecha FROM eventos_salud WHERE animal_id = ? ORDER BY fecha DESC", (animal_id,))
    datos = cur.fetchall()
    conn.close()
    return datos

# Función para obtener un resumen de eventos de salud por tipo para un animal específico
def obtener_resumen_salud(id_animal):
    conn = obtener_conexion()
    cur = conn.cursor()
    cur.execute("SELECT tipo, COUNT(*) FROM eventos_salud WHERE animal_id = ? GROUP BY tipo", (id_animal,))
    resumen = cur.fetchall()
    conn.close()
    return resumen

# Función para registrar un evento de salud completo
def registrar_evento_completo(id_animal, tipo, descripcion, fecha, costo, dias_retiro, recordatorio):
    try:
        conn = obtener_conexion()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO eventos_salud (animal_id, tipo, descripcion, fecha, costo, dias_retiro, recordatorio)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (id_animal, tipo, descripcion, fecha, costo, dias_retiro, recordatorio))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error al registrar evento: {e}")
        return False

# Función para contar el total de animales registrados
def contar_total_animales():
    conn = obtener_conexion()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM animales")
    res = cur.fetchone()
    conn.close()
    return res[0] if res else 0

# Función para contar animales por estado
def contar_por_estado(estado):
    conn = obtener_conexion()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM animales WHERE estado = ?", (estado,))
    res = cur.fetchone()
    conn.close()
    return res[0] if res else 0

# Función para obtener todos los animales con un filtro opcional
def obtener_todos_los_animales(filtro=""):
    conn = obtener_conexion()
    cur = conn.cursor()
    if filtro == "":
        cur.execute("SELECT id, arete, raza, sexo, estado, crias, fecha_ingreso FROM animales")
    else:
        cur.execute("SELECT id, arete, raza, sexo, estado, crias, fecha_ingreso FROM animales WHERE arete LIKE ?", (f'%{filtro}%',))
    datos = cur.fetchall()
    conn.close()
    return datos

# Función para obtener hembras
def obtener_hembras():
    conn = obtener_conexion()
    cur = conn.cursor()
    cur.execute("SELECT id, arete FROM animales WHERE sexo='Hembra' ORDER BY arete")
    datos = cur.fetchall()
    conn.close()
    return datos

# Función para obtener la producción de leche de un animal específico
def obtener_produccion_hoy():
    """Retorna litros totales registrados HOY (solo la fecha, sin importar la hora)."""
    try:
        conn = obtener_conexion()
        cur = conn.cursor()
        cur.execute("""
            SELECT COALESCE(SUM(litros), 0)
            FROM produccion_leche_animal
            WHERE DATE(fecha) = date('now','localtime')
        """)
        val = cur.fetchone()[0]
        conn.close()
        return val or 0
    except Exception as e:
        print("Error en obtener_produccion_hoy:", e)
        return 0

# Función para registrar la producción de leche de un animal específico
def registrar_produccion_animal(animal_id, litros, notas=""):
    try:
        conn = obtener_conexion()
        cur = conn.cursor()
        cur.execute("INSERT INTO produccion_leche_animal (animal_id, fecha, litros, notas) VALUES (?, datetime('now','localtime'), ?, ?)", (animal_id, litros, notas))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error al registrar producción: {e}")
        return False

# Función para obtener los últimos registros de producción
def obtener_ultimos_registros_produccion(limite=10):
    conn = obtener_conexion()
    cur = conn.cursor()
    cur.execute("""
        SELECT a.arete, p.fecha, p.litros, p.notas, p.id
        FROM produccion_leche_animal p
        JOIN animales a ON p.animal_id = a.id
        ORDER BY p.fecha DESC, p.id DESC
        LIMIT ?
    """, (limite,))
    datos = cur.fetchall()
    conn.close()
    return datos

# Función para eliminar un registro de producción específico
def eliminar_registro_produccion(registro_id):
    try:
        conn = obtener_conexion()
        cur = conn.cursor()
        cur.execute("DELETE FROM produccion_leche_animal WHERE id = ?", (registro_id,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error al eliminar registro: {e}")
        return False

# Función para obtener la producción de leche de los últimos 7 días
def obtener_produccion_semana():
    """Últimos 7 días de producción agrupados por fecha (sin hora)."""
    try:
        conn = obtener_conexion()
        cur = conn.cursor()
        cur.execute("""
            SELECT DATE(fecha) as dia, SUM(litros)
            FROM produccion_leche_animal
            WHERE DATE(fecha) >= date('now','localtime', '-6 days')
            GROUP BY dia
            ORDER BY dia DESC
        """)
        datos = cur.fetchall()
        conn.close()
        return datos
    except Exception as e:
        print("Error en obtener_produccion_semana:", e)
        return []

# Función para contar hembras con crías y el total de crías
def contar_hembras_con_crias():
    try:
        conn = obtener_conexion()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM animales WHERE sexo='Hembra' AND crias > 0")
        val = cur.fetchone()[0]
        cur.execute("SELECT SUM(crias) FROM animales WHERE sexo='Hembra' AND crias > 0")
        total = cur.fetchone()[0] or 0
        conn.close()
        return val, total
    except Exception as e:
        print("Error en contar_hembras_con_crias:", e)
        return 0, 0

# Función para obtener hembras específicas con crías y sus detalles
def obtener_hembras_con_crias():
    try:
        conn = obtener_conexion()
        cur = conn.cursor()
        cur.execute("SELECT arete, raza, crias, estado FROM animales WHERE sexo='Hembra' AND crias > 0 ORDER BY crias DESC")
        datos = cur.fetchall()
        conn.close()
        return datos
    except Exception as e:
        print("Error en obtener_hembras_con_crias:", e)
        return []

# Función para obtener animales en estado crítico o en tratamiento
def obtener_criticos_y_tratamiento():
    try:
        conn = obtener_conexion()
        cur = conn.cursor()
        cur.execute("""
            SELECT arete, raza, estado, sexo, crias FROM animales
            WHERE estado IN ('Tratamiento','Crítico','Critico')
            ORDER BY
                CASE WHEN estado IN ('Crítico', 'Critico') THEN 0 ELSE 1 END,
                arete
        """)
        datos = cur.fetchall()
        conn.close()
        return datos
    except Exception as e:
        print("Error en obtener_criticos_y_tratamiento:", e)
        return []

# Función para contar animales por sexo
def contar_por_estado_sexo(sexo):
    try:
        conn = obtener_conexion()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM animales WHERE sexo=?", (sexo,))
        val = cur.fetchone()[0]
        conn.close()
        return val or 0
    except Exception as e:
        print("Error en contar_por_estado_sexo:", e)
        return 0

# Función para eliminar un animal y sus registros asociados
def eliminar_animal(id_animal):
    """Borra el animal, sus eventos de salud y su producción registrada."""
    conn = obtener_conexion()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM eventos_salud WHERE animal_id = ?", (id_animal,))
        cur.execute("DELETE FROM produccion_leche_animal WHERE animal_id = ?", (id_animal,))
        cur.execute("DELETE FROM animales WHERE id = ?", (id_animal,))
        conn.commit()
        exito = True
    except Exception as e:
        print(f"Error al eliminar animal: {e}")
        conn.rollback()
        exito = False
    finally:
        conn.close()
    return exito
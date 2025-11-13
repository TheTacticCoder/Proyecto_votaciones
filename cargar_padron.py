import db  # Reutilizamos nuestro conector
import csv # Para leer el archivo CSV

def cargar_datos_maestros():
    print("Iniciando carga de padrón maestro...")
    
    conn = db.get_db_connection()
    if conn is None:
        print("No hay conexión a la DB.")
        return
        
    cursor = conn.cursor()
    
    # Comando SQL para insertar (si ya existe, no hace nada)
    sql_insert = """
    INSERT INTO padron (id_votante, ha_votado) VALUES (%s, %s)
    ON CONFLICT (id_votante) DO NOTHING;
    """
    
    try:
        # Abrimos el archivo CSV
        with open('padron.csv', 'r') as f:
            reader = csv.reader(f)
            next(reader) # Saltamos la primera línea (el título "id")
            
            count = 0
            for fila in reader:
                if fila: # Si la línea no está vacía
                    id_votante = fila[0]
                    # Insertamos en la DB
                    cursor.execute(sql_insert, (id_votante, 0))
                    count += 1
            
        conn.commit()
        print(f"¡Éxito! Se procesaron {count} registros del padrón.")
        
    except FileNotFoundError:
        print("ERROR: No encuentro el archivo 'padron_maestro.csv'. ¿Ya lo creaste?")
    except Exception as e:
        print(f"Ocurrió un error: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    # Aseguramos que la tabla exista antes de insertar
    db.inicializar_db_postgres()
    cargar_datos_maestros()
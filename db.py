print("--- Checkpoint 1: Cargando db.py ---")
import psycopg2

# --- Configuración de la Conexión ---
DB_HOST = "localhost"
DB_NAME = "postgres"  
DB_USER = "postgres"  
DB_PASS = "Glorialwav3" 

def get_db_connection():
    """Crea y retorna una nueva conexión a la DB."""
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            client_encoding='utf8' # Para manejar acentos
        )
        return conn
    except Exception as e:
        print("--- ¡ERROR DE CONEXIÓN! ---")
        print("La conexión a la base de datos falló.")
        print("REVISA QUE TU CONTRASEÑA, USUARIO y NOMBRE DE DB sean correctos.")
        print("El error original de Python es este:")
        print(repr(e)) # 'repr(e)' es la forma segura de imprimirlo
        return None

def inicializar_db_postgres():
    """Crea la tabla 'padron' y las nuevas tablas si no existen."""
    
    # 1. Tabla de votantes
    sql_create_padron = """
    CREATE TABLE IF NOT EXISTS padron (
        id_votante TEXT PRIMARY KEY,
        ha_votado INTEGER DEFAULT 0
    );
    """
    
    # 2. NUEVA: Tabla de tokens (la tómbola)
    sql_create_tokens = """
    CREATE TABLE IF NOT EXISTS tokens_validos (
        token TEXT PRIMARY KEY
    );
    """
    
    # 3. NUEVA: La urna digital
    sql_create_urna = """
    CREATE TABLE IF NOT EXISTS urna (
        id_voto SERIAL PRIMARY KEY,
        voto_cifrado TEXT
    );
    """

    conn = get_db_connection()
    if conn is None:
        return

    try:
        cursor = conn.cursor()
        # Ejecutamos los 3 comandos
        cursor.execute(sql_create_padron)
        cursor.execute(sql_create_tokens)
        cursor.execute(sql_create_urna)
        
        conn.commit()
        print("Tablas 'padron', 'tokens_validos' y 'urna' aseguradas.")
        
    except Exception as e:
        print(f"Error al inicializar tablas: {e}")
    finally:
        if conn:
            cursor.close()
            conn.close()

def verificar_votante_db_postgres(id_votante):
    """Verifica el estado del votante en la DB."""
    sql_select = "SELECT ha_votado FROM padron WHERE id_votante = %s;"
    conn = get_db_connection()
    if conn is None: return "ERROR"
        
    try:
        cursor = conn.cursor()
        cursor.execute(sql_select, (id_votante,))
        resultado = cursor.fetchone()
    except Exception as e:
        print(f"Error al verificar votante: {e}")
        return "ERROR"
    finally:
        if conn:
            cursor.close()
            conn.close()
            
    if resultado is None:
        return "NO_EXISTE"
    
    ha_votado = resultado[0]
    
    if ha_votado == 1:
        return "YA_VOTO"
    else:
        return "PUEDE_VOTAR"

def registrar_voto_db_postgres(id_votante):
    """Actualiza la DB para marcar que un votante ya votó."""
    sql_update = "UPDATE padron SET ha_votado = 1 WHERE id_votante = %s AND ha_votado = 0;"
    conn = get_db_connection()
    if conn is None: return False
        
    try:
        cursor = conn.cursor()
        cursor.execute(sql_update, (id_votante,))
        conn.commit()
        filas_afectadas = cursor.rowcount
        return filas_afectadas > 0
            
    except Exception as e:
        print(f"Error al registrar voto: {e}")
        return False
    finally:
        if conn:
            cursor.close()
            conn.close()

# --- NUEVAS FUNCIONES ---

def guardar_token_valido(token):
    """Guarda un token recién generado en la tómbola."""
    sql = "INSERT INTO tokens_validos (token) VALUES (%s)"
    conn = get_db_connection()
    if conn is None: return False
    
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (token,))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error al guardar token: {e}")
        return False
    finally:
        if conn:
            cursor.close()
            conn.close()

def verificar_y_usar_token(token):
    """Verifica si un token está en la tómbola y lo 'quema' (borra)."""
    sql = "DELETE FROM tokens_validos WHERE token = %s"
    conn = get_db_connection()
    if conn is None: return False
    
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (token,))
        conn.commit()
        
        if cursor.rowcount > 0:
            return True # Token válido y quemado
        else:
            return False # Token inválido
            
    except Exception as e:
        print(f"Error al verificar/usar token: {e}")
        return False
    finally:
        if conn:
            cursor.close()
            conn.close()

def guardar_voto_en_urna(voto_cifrado):
    """Guarda el voto anónimo en la urna final."""
    sql = "INSERT INTO urna (voto_cifrado) VALUES (%s)"
    conn = get_db_connection()
    if conn is None: return False
    
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (voto_cifrado,))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error al guardar voto en urna: {e}")
        return False
    finally:
        if conn:
            cursor.close()
            conn.close()
            
import db  # Reutilizamos nuestro módulo de base de datos
from collections import Counter # Una herramienta de Python para contar cosas

def realizar_conteo():
    """
    Se conecta a la DB, lee la tabla 'urna' y cuenta los votos.
    """
    
    print("Iniciando conexión para el escrutinio...")
    conn = db.get_db_connection()
    if conn is None:
        print("No se pudo conectar a la DB. No se puede contar.")
        return

    # Usaremos una lista para guardar todos los votos que leamos
    lista_de_votos = []
    
    try:
        cursor = conn.cursor()
        
        # 1. Pedimos a la DB todos los votos de la urna
        sql_select = "SELECT voto_cifrado FROM urna;"
        cursor.execute(sql_select)
        
        # fetchall() nos trae todos los resultados
        # El resultado será una lista de tuplas, ej: [ ('PARTIDO_SOL',), ('PARTIDO_LUNA',), ('PARTIDO_SOL',) ]
        resultados = cursor.fetchall()
        
        # 2. "Aplanamos" esa lista
        for tupla_voto in resultados:
            lista_de_votos.append(tupla_voto[0]) # Sacamos 'PARTIDO_SOL' de ('PARTIDO_SOL',)
            
    except Exception as e:
        print(f"Error durante el conteo: {e}")
    finally:
        if conn:
            cursor.close()
            conn.close()
            print("Conexión de escrutinio cerrada.")
    
    # 3. ¡Contar los votos!
    # Counter() es una maravilla: toma la lista [ 'SOL', 'LUNA', 'SOL' ]
    # y la convierte en un diccionario: { 'SOL': 2, 'LUNA': 1 }
    conteo_final = Counter(lista_de_votos)
    
    # 4. Presentar los resultados
    print("\n--- 🗳️ RESULTADOS FINALES DE LA ELECCIÓN 🗳️ ---")
    
    if not conteo_final:
        print("La urna está vacía. No se emitieron votos.")
        return
        
    # .most_common() los ordena de más votado a menos votado
    for partido, total in conteo_final.most_common():
        print(f"   {partido}: {total} votos")
        
    print("--------------------------------------------------")

# --- Esto hace que el script se ejecute ---
if __name__ == "__main__":
    print("===========================================")
    print("LA VOTACIÓN HA TERMINADO")
    print("Iniciando el Escrutinio (Conteo)...")
    print("===========================================")
    
    realizar_conteo()
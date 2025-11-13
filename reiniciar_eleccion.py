import db

def reiniciar_sistema():
    print("⚠️  ATENCIÓN: ESTÁS A PUNTO DE BORRAR TODOS LOS VOTOS  ⚠️")
    confirmacion = input("¿Estás seguro? Escribe 'SI' (mayúsculas) para confirmar: ")
    
    if confirmacion != "SI":
        print("Operación cancelada. No se borró nada.")
        return

    print("\nReiniciando el sistema...")
    
    conn = db.get_db_connection()
    if conn is None:
        return

    try:
        cursor = conn.cursor()
        
        # 1. Borrar todos los votos de la urna
        cursor.execute("DELETE FROM urna;")
        print(f"✅ Urna vaciada. Votos eliminados.")
        
        # 2. Borrar cualquier token activo
        cursor.execute("DELETE FROM tokens_validos;")
        print(f"✅ Tokens eliminados.")
        
        # 3. Resetear el padrón (ha_votado = 0)
        # Esto permite que la gente registrada pueda votar otra vez
        cursor.execute("UPDATE padron SET ha_votado = 0;")
        print(f"✅ Padrón reseteado. Todos pueden votar de nuevo.")
        
        conn.commit()
        print("\n🚀 ¡SISTEMA LISTO PARA UNA NUEVA ELECCIÓN!")
        
    except Exception as e:
        print(f"Error al reiniciar: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    reiniciar_sistema()
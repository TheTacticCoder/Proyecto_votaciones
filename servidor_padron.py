print("--- Checkpoint 2: Cargando servidor_padron.py ---")
from flask import Flask, request, jsonify
import secrets
import db
print("--- Checkpoint 3: Importaciones completadas ---")

app = Flask(__name__)
print("--- Checkpoint 4: Aplicación Flask creada ---")

@app.route("/verificar_votante", methods=["POST"])
def manejar_verificacion():
    """
    Este es el 'endpoint' principal.
    Espera recibir un JSON como: {"id_votante": "GOME12345678"}
    """
    print("--- Checkpoint 7: Recibida petición en /verificar_votante ---")
    
    # 1. Obtener el ID que el votante envió
    datos = request.json
    id_votante = datos.get("id_votante")

    if not id_votante:
        return jsonify({"error": "ID de votante no proporcionado"}), 400

    # 2. Usar nuestra función de db.py para verificar el estado
    print(f"--- Checkpoint 8: Verificando ID {id_votante} en la DB ---")
    estado = db.verificar_votante_db_postgres(id_votante)

    # 3. Decidir qué hacer según el estado
    if estado == "PUEDE_VOTAR":
        # ¡Éxito! El votante es válido y no ha votado
        
        # 3a. Registramos que ya votó
        if db.registrar_voto_db_postgres(id_votante):
            
            # 3b. Creamos un token anónimo y seguro
            token_anonimo = secrets.token_hex(32) # Un token de 64 caracteres
            
            # ¡LÍNEA ACTUALIZADA!
            # 3c. Guardamos el token en la tómbola
            db.guardar_token_valido(token_anonimo)
            
            # 3d. Le enviamos el token al votante
            print(f"ID {id_votante} verificado, entregando token.")
            return jsonify({
                "mensaje": "Votante verificado correctamente",
                "token_anonimo": token_anonimo
            }), 200
        else:
            return jsonify({"error": "Error interno al registrar el voto"}), 500

    elif estado == "YA_VOTO":
        return jsonify({"error": "Este votante ya ha emitido su voto"}), 403
    
    elif estado == "NO_EXISTE":
        return jsonify({"error": "ID de votante no encontrado en el padrón"}), 404
        
    else:
        # Cubre el estado "ERROR"
        return jsonify({"error": "Error interno del servidor"}), 500

# --- Cómo ejecutar este servidor ---
if __name__ == "__main__":
    print("--- Checkpoint 5: Iniciando script principal ---")
    
    # 1. Prepara la base de datos (crea las 3 tablas si no existen)
    db.inicializar_db_postgres() 
    print("--- Checkpoint 6: Base de datos inicializada ---")
    
    # 2. Corre el servidor Flask
    print("Iniciando servidor Flask en http://localhost:5000 ...")
    app.run(debug=True, port=5000)
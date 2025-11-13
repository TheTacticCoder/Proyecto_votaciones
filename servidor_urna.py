from flask import Flask, request, jsonify
import db # Importamos nuestro módulo de base de datos

app = Flask(__name__)

@app.route("/emitir_voto", methods=["POST"])
def recibir_voto():
    """
    Este endpoint recibe el token anónimo y el voto.
    Espera un JSON como:
    {
        "token_anonimo": "un-token-largo-que-dio-el-padron",
        "voto": "PARTIDO_SOL"
    }
    """
    
    # 1. Obtener los datos que envía el votante
    datos = request.json
    token_anonimo = datos.get("token_anonimo")
    voto = datos.get("voto") # En un sistema real, esto estaría cifrado

    if not token_anonimo or not voto:
        return jsonify({"error": "Falta el token o el voto"}), 400

    # 2. ¡El paso MÁGICO de anonimato!
    # Esta función (que ya está en db.py) hace 2 cosas en 1:
    #   a) Revisa si el token existe en la tabla 'tokens_validos'.
    #   b) Si existe, lo BORRA (para que no se pueda usar 2 veces).
    if db.verificar_y_usar_token(token_anonimo):
        
        # 3. El token era válido, así que guardamos el voto
        # Nota: Guardamos el 'voto' pero NUNCA el 'token'.
        # Así, no hay forma de ligar el voto al token (que ya se borró).
        db.guardar_voto_en_urna(voto)
        
        print(f"¡Voto anónimo recibido y guardado!")
        return jsonify({"mensaje": "Voto emitido y token quemado exitosamente"}), 200
        
    else:
        # Si la función de arriba da False, es porque el token:
        # 1. Nunca existió.
        # 2. Ya fue usado (quemado).
        print(f"ALERTA: Intento de re-uso o token inválido: {token_anonimo}")
        return jsonify({"error": "Token inválido o ya utilizado"}), 403

# --- Cómo ejecutar este servidor ---
if __name__ == "__main__":
    
    # IMPORTANTE: ¡Usamos el puerto 5001!
    # El Padrón corre en 5000, la Urna en 5001.
    
    print("Iniciando Servidor de URNA en http://localhost:5001 ...")
    app.run(debug=True, port=5001)
import requests
import time
import os

# --- CONFIGURACIÓN ---
URL_PADRON = "http://localhost:5000/verificar_votante"
URL_URNA = "http://localhost:5001/emitir_voto"

def limpiar_pantalla():
    """Borra el texto de la consola para que se vea limpio."""
    if os.name == 'nt':
        os.system('cls') # Para Windows
    else:
        os.system('clear') # Para Mac/Linux

def mostrar_titulo():
    print("\n" + "="*40)
    print("   🗳️  SISTEMA DE VOTACIÓN SEGURO  🗳️   ")
    print("="*40)

def iniciar_casilla():
    while True:
        limpiar_pantalla()
        mostrar_titulo()
        print("\nBienvenido, ciudadano.")
        
        # 1. PASO 1: IDENTIFICACIÓN
        # -----------------------------------------
        id_usuario = input("\n>> Ingrese su ID (Número Celular): ")
        
        if not id_usuario:
            continue # Si da Enter vacío, reinicia
            
        print("\nVerificando en el Padrón Electoral...")
        time.sleep(1) # Simula que piensa
        
        try:
            # Hablamos con el Servidor Padrón (Puerto 5000)
            respuesta = requests.post(URL_PADRON, json={"id_votante": id_usuario})
            
            if respuesta.status_code == 200:
                # ¡Éxito! Tenemos token
                datos = respuesta.json()
                mi_token = datos['token_anonimo']
                print("✅ Identidad verificada. Puede votar.")
                time.sleep(1.5)
                
                # 2. PASO 2: VOTACIÓN (EL MENÚ)
                # -----------------------------------------
                while True:
                    limpiar_pantalla()
                    mostrar_titulo()
                    print(f"\nID Verificado: {id_usuario}")
                    print("\nElija una opción:")
                    print(" [1] PRI")
                    print(" [2] MORENA")
                    print(" [3] PAN")
                    print("----------------")
                    
                    opcion = input(">> Escriba el número de su elección: ")
                    
                    voto_final = ""
                    if opcion == "1":
                        voto_final = "PRI"
                    elif opcion == "2":
                        voto_final = "MORENA"
                    elif opcion == "3":
                        voto_final = "PAN"
                    else:
                        print("❌ Opción inválida, intente de nuevo.")
                        time.sleep(1)
                        continue
                    
                    # 3. PASO 3: EMITIR VOTO (A LA URNA)
                    # -----------------------------------------
                    print(f"\nEnviando voto secreto por {voto_final}...")
                    time.sleep(1)
                    
                    # Hablamos con el Servidor Urna (Puerto 5001)
                    resp_urna = requests.post(URL_URNA, json={
                        "token_anonimo": mi_token,
                        "voto": voto_final
                    })
                    
                    if resp_urna.status_code == 200:
                        print("\n✅ ¡SU VOTO HA SIDO REGISTRADO!")
                        print("Gracias por participar en la democracia digital.")
                        input("\n(Presione Enter para finalizar y limpiar la pantalla...)")
                        break # Sale del bucle y vuelve al inicio para otro votante
                    else:
                        print(f"\n❌ Error en la urna: {resp_urna.json().get('error')}")
                        input("Presione Enter para continuar...")
                        break

            elif respuesta.status_code == 403:
                print("\n⛔ ALERTA: Este ciudadano YA VOTÓ anteriormente.")
                input("Presione Enter para continuar...")
                
            elif respuesta.status_code == 404:
                print("\n❌ ERROR: No está en el padrón o ID incorrecto.")
                input("Presione Enter para continuar...")
                
        except requests.exceptions.ConnectionError:
            print("\n⚠️  ERROR: No se pudo conectar con los servidores.")
            print("Asegúrate de que 'servidor_padron.py' y 'servidor_urna.py' estén corriendo.")
            input("Presione Enter para intentar de nuevo...")

if __name__ == "__main__":
    iniciar_casilla()
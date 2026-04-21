import socket
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from common.crypto_utils import generate_file_hash, decrypt_file
from common.network_utils import send_file, receive_file, send_command


VAULT_KEY = b"CeciEstUneCleSecreteDe32Octets!!"

def download_from_vault(filename, server_ip="127.0.0.1"):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((server_ip, 5000))
        
        # 1. Envoyer la requête de téléchargement
        send_command(sock, f"DOWNLOAD:{filename}")
        
        # 2. Recevoir le fichier chiffré (.enc)
        print(f"[*] Réception de {filename} chiffré...")
        enc_path, received_hash = receive_file(sock, "./")
        
        if enc_path:
            # 3. Déchiffrement local
            print("[*] Déchiffrement en cours...")
            result = decrypt_file(enc_path, VAULT_KEY)
            
            if result:
                print(f"[OK] Fichier déchiffré avec succès : {result}")
                os.remove(enc_path) # Nettoyage du fichier chiffré temporaire
            else:
                print("[ERREUR] Échec du déchiffrement (Clé incorrecte ou corrompue).")
    except Exception as e:
        print(f"[!] Erreur : {e}")
    finally:
        sock.close()


def upload_to_vault(file_path, server_ip="127.0.0.1"):
    if not os.path.exists(file_path):
        print("Fichier introuvable.")
        return

    # 1. Production de la signature (SHA-256)
    print(f"[*] Calcul de l'empreinte pour {file_path}...")
    file_hash = generate_file_hash(file_path)
    
    # 2. Connexion et transfert
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((server_ip, 5000))
        send_command(sock, "UPLOAD")
        print(f"[*] Envoi du fichier au serveur...")
        send_file(sock, file_path, file_hash)
        print("[OK] Transfert terminé.")
    except Exception as e:
        print(f"[!] Erreur : {e}")
    finally:
        sock.close()

if __name__ == "__main__":
    # Usage: python client.py download secret.txt
    if len(sys.argv) > 2:
        action = sys.argv[1].lower()
        server_ip = sys.argv[2]
        target = sys.argv[3]
        if action == "upload":
            upload_to_vault(target, server_ip)
            pass 
        elif action == "download":
            download_from_vault(target, server_ip)
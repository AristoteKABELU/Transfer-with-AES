import socket
import sys
import os

# Ajout du dossier parent au path pour importer 'common'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from common.crypto_utils import generate_file_hash, encrypt_file
from common.network_utils import receive_file

VAULT_KEY = b"CeciEstUneCleSecreteDe32Octets!!" # 32 bytes pour AES-256
STORAGE_DIR = "vault_storage"

if not os.path.exists(STORAGE_DIR):
    os.makedirs(STORAGE_DIR)

def start_server():
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.bind(('0.0.0.0', 5000))
    server_sock.listen(5)
    print("[SERVER] Coffre-fort numérique en attente...")

    while True:
        client_sock, addr = server_sock.accept()
        print(f"[+] Connexion de {addr}")
        
        # 1. Réception du fichier
        local_path, client_hash = receive_file(client_sock, STORAGE_DIR)
        
        if local_path:
            # 2. Vérification de l'empreinte (Intégrité)
            server_hash = generate_file_hash(local_path)
            
            if server_hash == client_hash:
                print(f"[OK] Empreinte valide pour {local_path}. Chiffrement activé.")
                # 3. Chiffrement AES
                enc_path = encrypt_file(local_path, VAULT_KEY)
                os.remove(local_path) # On supprime le fichier en clair
                print(f"[OK] Fichier stocké en toute sécurité : {enc_path}")
            else:
                print("[ERREUR] Empreinte invalide ! Fichier corrompu ou modifié.")
                os.remove(local_path)
        
        client_sock.close()

if __name__ == "__main__":
    start_server()
import socket
import sys
import os

# Ajout du dossier parent au path pour importer 'common'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from common.crypto_utils import generate_file_hash, encrypt_file
from common.network_utils import receive_file, send_file, receive_command
VAULT_KEY = b"CeciEstUneCleSecreteDe32Octets!!" # 32 bytes pour AES-256
STORAGE_DIR = "vault_storage"

if not os.path.exists(STORAGE_DIR):
    os.makedirs(STORAGE_DIR)

def start_server():
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.bind(('0.0.0.0', 5000))
    server_sock.listen(5)

    while True:
        print("En attente d'une connexion....")
        client_sock, addr = server_sock.accept()
        request = receive_command(client_sock) # On attend "UPLOAD" ou "DOWNLOAD"
        print(request)
        if request == "UPLOAD":
            local_path, client_hash = receive_file(client_sock, STORAGE_DIR)
            if local_path and generate_file_hash(local_path) == client_hash:
                encrypt_file(local_path, VAULT_KEY)
                os.remove(local_path)
                print(f"[OK] Fichier chiffré et stocké pour {addr}")

        elif request.startswith("DOWNLOAD"):
            # Format attendu : "DOWNLOAD:nom_du_fichier.txt"
            _, filename = request.split(":")
            enc_path = os.path.join(STORAGE_DIR, filename + ".enc")
            
            if os.path.exists(enc_path):
                print(f"[+] Envoi du fichier chiffré {filename} à {addr}")
                # On envoie le hash du fichier chiffré pour l'intégrité du transfert
                enc_hash = generate_file_hash(enc_path)
                send_file(client_sock, enc_path, enc_hash)
            else:
                print(f"[!] Fichier {filename} introuvable dans le coffre.")
        
        client_sock.close()

if __name__ == "__main__":
    start_server()
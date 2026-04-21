import socket
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from common.crypto_utils import generate_file_hash
from common.network_utils import send_file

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
        print(f"[*] Envoi du fichier au serveur...")
        send_file(sock, file_path, file_hash)
        print("[OK] Transfert terminé.")
    except Exception as e:
        print(f"[!] Erreur : {e}")
    finally:
        sock.close()

if __name__ == "__main__":
    # Utilisation : python client.py mon_fichier.txt
    if len(sys.argv) > 1:
        upload_to_vault(sys.argv[1])
    else:
        print("Usage: python client.py <nom_du_fichier>")
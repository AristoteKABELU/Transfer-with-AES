import socket
import os

def send_file(sock, file_path, file_hash):
    """Envoie un fichier avec son nom et son hash."""
    file_name = os.path.basename(file_path)
    file_size = os.path.getsize(file_path)
    
    # Protocole simple : Nom|Taille|Hash
    header = f"{file_name}|{file_size}|{file_hash}".encode()
    sock.send(header.ljust(1024)) # Header fixe de 1024 octets
    
    with open(file_path, "rb") as f:
        while chunk := f.read(4096):
            sock.send(chunk)

def receive_file(sock, destination_dir):
    """Reçoit un fichier et retourne (chemin_local, hash_recu)."""
    header = sock.recv(1024).decode().strip()
    if not header: return None, None
    
    file_name, file_size, received_hash = header.split('|')
    file_size = int(file_size)
    local_path = os.path.join(destination_dir, file_name)
    
    received_bytes = 0
    with open(local_path, "wb") as f:
        while received_bytes < file_size:
            data = sock.recv(min(4096, file_size - received_bytes))
            if not data: break
            f.write(data)
            received_bytes += len(data)
            
    return local_path, received_hash


def send_command(sock, command):
    """Envoie une commande textuelle au serveur."""
    sock.send(command.encode().ljust(1024))

def receive_command(sock):
    """Reçoit une commande textuelle."""
    data = sock.recv(1024).decode().strip()
    return data
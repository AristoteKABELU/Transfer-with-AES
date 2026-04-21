import hashlib
import os
from Crypto.Cipher import AES

def generate_file_hash(file_path):
    """Calcule l'empreinte SHA-256 d'un fichier."""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

def encrypt_file(file_path, key):
    """Chiffre un fichier avec AES-GCM."""
    # AES-256 nécessite une clé de 32 octets
    cipher = AES.new(key, AES.MODE_GCM)
    with open(file_path, "rb") as f:
        data = f.read()
    
    ciphertext, tag = cipher.encrypt_and_digest(data)
    
    enc_file_path = file_path + ".enc"
    with open(enc_file_path, "wb") as f:
        # On enregistre le nonce (16 octets) et le tag (16 octets) au début
        f.write(cipher.nonce)
        f.write(tag)
        f.write(ciphertext)
    return enc_file_path

def decrypt_file(enc_file_path, key):
    """Déchiffre un fichier AES-GCM."""
    with open(enc_file_path, "rb") as f:
        nonce = f.read(16)
        tag = f.read(16)
        ciphertext = f.read()
    
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    try:
        data = cipher.decrypt_and_verify(ciphertext, tag)
        output_path = enc_file_path.replace(".enc", ".dec")
        with open(output_path, "wb") as f:
            f.write(data)
        return output_path
    except ValueError:
        return None
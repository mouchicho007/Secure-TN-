from cryptography.fernet import Fernet
import os

# Récupérer la clé de chiffrement depuis les variables d'environnement.
# En production, cette clé DOIT être définie et sécurisée.
ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY", Fernet.generate_key().decode())

fernet = Fernet(ENCRYPTION_KEY.encode())

def encrypt_data(data: str) -> str:
    """Chiffre une chaîne de caractères."""
    if not data:
        return ""
    return fernet.encrypt(data.encode()).decode()

def decrypt_data(encrypted_data: str) -> str:
    """Déchiffre une chaîne de caractères."""
    if not encrypted_data:
        return ""
    return fernet.decrypt(encrypted_data.encode()).decode()



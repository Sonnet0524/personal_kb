"""
Encryption utilities.
"""
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import os


class Encryptor:
    def __init__(self, password: str = None, salt: bytes = None):
        self.password = password or "default_key"
        self.salt = salt or b'knowledge_assistant_salt'
        self._fernet = self._create_fernet()
    
    def _create_fernet(self) -> Fernet:
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=self.salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(
            kdf.derive(self.password.encode())
        )
        return Fernet(key)
    
    def encrypt(self, data: str) -> str:
        return self._fernet.encrypt(data.encode()).decode()
    
    def decrypt(self, encrypted_data: str) -> str:
        return self._fernet.decrypt(encrypted_data.encode()).decode()
    
    def encrypt_file(self, file_path: str, output_path: str = None):
        output = output_path or file_path + '.enc'
        with open(file_path, 'rb') as f:
            data = f.read()
        encrypted = self._fernet.encrypt(data)
        with open(output, 'wb') as f:
            f.write(encrypted)
    
    def decrypt_file(self, file_path: str, output_path: str = None):
        output = output_path or file_path.replace('.enc', '')
        with open(file_path, 'rb') as f:
            encrypted = f.read()
        data = self._fernet.decrypt(encrypted)
        with open(output, 'wb') as f:
            f.write(data)


_encryptor: Encryptor = None


def get_encryptor(password: str = None) -> Encryptor:
    global _encryptor
    if _encryptor is None:
        _encryptor = Encryptor(password)
    return _encryptor

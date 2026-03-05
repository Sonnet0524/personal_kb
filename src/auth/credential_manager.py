"""
Credential manager using system keyring.
"""
from typing import Optional
import keyring


SERVICE_NAME = "KnowledgeAssistant"


class CredentialManager:
    def __init__(self, service_name: str = SERVICE_NAME):
        self.service_name = service_name
    
    def save_credential(self, key: str, value: str):
        keyring.set_password(self.service_name, key, value)
    
    def get_credential(self, key: str) -> Optional[str]:
        try:
            return keyring.get_password(self.service_name, key)
        except Exception:
            return None
    
    def delete_credential(self, key: str):
        try:
            keyring.delete_password(self.service_name, key)
        except Exception:
            pass
    
    def save_credentials(self, credentials: dict):
        for key, value in credentials.items():
            self.save_credential(key, value)
    
    def get_credentials(self, keys: list) -> dict:
        return {key: self.get_credential(key) for key in keys}
    
    def clear_all(self):
        pass


_credential_manager: Optional[CredentialManager] = None


def get_credential_manager() -> CredentialManager:
    global _credential_manager
    if _credential_manager is None:
        _credential_manager = CredentialManager()
    return _credential_manager

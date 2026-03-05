"""
Base adapter for web systems.
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Optional


class BaseSystemAdapter(ABC):
    def __init__(self, system_name: str, browser_engine, credential_manager):
        self.system_name = system_name
        self.browser = browser_engine
        self.creds = credential_manager
        self._logged_in = False
    
    @abstractmethod
    def login(self) -> bool:
        pass
    
    @abstractmethod
    def logout(self):
        pass
    
    @abstractmethod
    def search_files(self, keyword: str, filters: Dict = None) -> List[Dict]:
        pass
    
    @abstractmethod
    def download_file(self, file_id: str, save_path: str) -> str:
        pass
    
    @abstractmethod
    def get_file_preview(self, file_id: str) -> str:
        pass
    
    def is_logged_in(self) -> bool:
        return self._logged_in
    
    def ensure_login(self) -> bool:
        if not self._logged_in:
            return self.login()
        return True

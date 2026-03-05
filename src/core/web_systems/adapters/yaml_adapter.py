"""
YAML-configured web system adapter.
"""
from typing import List, Dict, Optional
import yaml
from pathlib import Path
from .adapter_base import BaseSystemAdapter
from ...browser import Navigator
from ...auth import get_credential_manager


class YamlAdapter(BaseSystemAdapter):
    def __init__(
        self,
        system_name: str,
        config_path: str,
        browser_engine,
        credential_manager=None
    ):
        super().__init__(
            system_name,
            browser_engine,
            credential_manager or get_credential_manager()
        )
        
        self.config_path = Path(config_path)
        self.config = self._load_config()
        self._page = None
        self._navigator = None
    
    def _load_config(self) -> Dict:
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def login(self) -> bool:
        try:
            login_config = self.config.get('login', {})
            credentials_key = self.config.get('credentials', {}).get('username_key', f'{self.system_name}_user')
            password_key = self.config.get('credentials', {}).get('password_key', f'{self.system_name}_pass')
            
            username = self.creds.get_credential(credentials_key)
            password = self.creds.get_credential(password_key)
            
            if not username or not password:
                return False
            
            self._page = self.browser.create_page(self.system_name)
            self._navigator = Navigator(self._page)
            
            variables = {
                'username': username,
                'password': password
            }
            
            self._navigator.execute_steps(login_config.get('steps', []), variables)
            
            self._logged_in = True
            return True
            
        except Exception as e:
            print(f"Login failed for {self.system_name}: {e}")
            self._logged_in = False
            return False
    
    def logout(self):
        try:
            if self._page:
                self._page.close()
                self._page = None
                self._navigator = None
        except Exception:
            pass
        finally:
            self._logged_in = False
    
    def search_files(self, keyword: str, filters: Dict = None) -> List[Dict]:
        if not self.ensure_login():
            return []
        
        try:
            search_config = self.config.get('search_files', {})
            
            variables = {
                'keyword': keyword,
                **(filters or {})
            }
            
            self._navigator.execute_steps(search_config.get('steps', []), variables)
            
            result_config = search_config.get('result', {})
            results = self._navigator.extract_data(result_config, variables)
            
            return results
            
        except Exception as e:
            print(f"Search failed for {self.system_name}: {e}")
            return []
    
    def download_file(self, file_id: str, save_path: str) -> str:
        if not self.ensure_login():
            raise Exception("Not logged in")
        
        download_config = self.config.get('download_file', {})
        
        variables = {
            'file_id': file_id,
            'download_dir': save_path
        }
        
        self._navigator.execute_steps(download_config.get('steps', []), variables)
        
        result_config = download_config.get('result', {})
        result = self._navigator.extract_data(result_config, variables)
        
        return result[0] if result else ""
    
    def get_file_preview(self, file_id: str) -> str:
        preview_config = self.config.get('preview_file', {})
        
        if not preview_config:
            return ""
        
        variables = {'file_id': file_id}
        
        self._navigator.execute_steps(preview_config.get('steps', []), variables)
        
        return ""

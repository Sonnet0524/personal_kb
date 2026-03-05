"""
Web systems manager for managing multiple external systems.
"""
from typing import Dict, List, Optional
from pathlib import Path
import yaml


class WebSystemsManager:
    def __init__(self, browser_engine, credential_manager, db, config_dir: str):
        self.browser = browser_engine
        self.creds = credential_manager
        self.db = db
        self.config_dir = Path(config_dir)
        self._adapters: Dict[str, any] = {}
        self._load_systems()
    
    def _load_systems(self):
        if not self.config_dir.exists():
            return
        
        from .adapters.yaml_adapter import YamlAdapter
        
        for config_file in self.config_dir.glob('*.yaml'):
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = yaml.safe_load(f)
                
                system_name = config.get('name', config_file.stem)
                
                adapter = YamlAdapter(
                    system_name=system_name,
                    config_path=str(config_file),
                    browser_engine=self.browser,
                    credential_manager=self.creds
                )
                
                self._adapters[system_name] = adapter
                
            except Exception as e:
                print(f"Failed to load system from {config_file}: {e}")
    
    def get_system_names(self) -> List[str]:
        return list(self._adapters.keys())
    
    def get_adapter(self, system_name: str):
        return self._adapters.get(system_name)
    
    def search_all_systems(self, keyword: str, filters: Dict = None) -> Dict[str, List]:
        results = {}
        
        for name, adapter in self._adapters.items():
            try:
                files = adapter.search_files(keyword, filters)
                results[name] = files
            except Exception as e:
                print(f"Search failed for {name}: {e}")
                results[name] = []
        
        return results
    
    def login_system(self, system_name: str) -> bool:
        adapter = self._adapters.get(system_name)
        if adapter:
            return adapter.login()
        return False
    
    def logout_system(self, system_name: str):
        adapter = self._adapters.get(system_name)
        if adapter:
            adapter.logout()
    
    def logout_all(self):
        for adapter in self._adapters.values():
            try:
                adapter.logout()
            except Exception:
                pass
    
    def add_system_config(self, system_name: str, config: Dict, credentials: Dict = None):
        config_path = self.config_dir / f"{system_name}.yaml"
        
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(config, f, allow_unicode=True, default_flow_style=False)
        
        if credentials:
            for key, value in credentials.items():
                self.creds.save_credential(key, value)
        
        from .adapters.yaml_adapter import YamlAdapter
        adapter = YamlAdapter(
            system_name=system_name,
            config_path=str(config_path),
            browser_engine=self.browser,
            credential_manager=self.creds
        )
        self._adapters[system_name] = adapter
    
    def remove_system(self, system_name: str):
        if system_name in self._adapters:
            self._adapters[system_name].logout()
            del self._adapters[system_name]
        
        config_path = self.config_dir / f"{system_name}.yaml"
        if config_path.exists():
            config_path.unlink()

"""
File system operations.
"""
import os
import shutil
from pathlib import Path
from typing import Optional, List
from datetime import datetime


class FileManager:
    def __init__(self, base_dir: str):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
    
    def get_notes_dir(self) -> Path:
        path = self.base_dir / 'notes'
        path.mkdir(exist_ok=True)
        return path
    
    def get_templates_dir(self) -> Path:
        path = self.base_dir / 'templates'
        path.mkdir(exist_ok=True)
        return path
    
    def get_downloads_dir(self) -> Path:
        path = self.base_dir / 'downloads'
        path.mkdir(exist_ok=True)
        return path
    
    def create_note(self, title: str, content: str = "", category: str = "") -> Path:
        notes_dir = self.get_notes_dir()
        if category:
            notes_dir = notes_dir / category
            notes_dir.mkdir(exist_ok=True)
        
        filename = self._sanitize_filename(title) + '.md'
        file_path = notes_dir / filename
        
        counter = 1
        while file_path.exists():
            filename = f"{self._sanitize_filename(title)}_{counter}.md"
            file_path = notes_dir / filename
            counter += 1
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(f"# {title}\n\n")
            f.write(content)
        
        return file_path
    
    def read_note(self, file_path: str) -> str:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def update_note(self, file_path: str, content: str):
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def delete_note(self, file_path: str):
        if os.path.exists(file_path):
            os.remove(file_path)
    
    def list_notes(self, category: Optional[str] = None) -> List[dict]:
        notes_dir = self.get_notes_dir()
        if category:
            notes_dir = notes_dir / category
        
        notes = []
        if notes_dir.exists():
            for file_path in notes_dir.rglob('*.md'):
                stat = file_path.stat()
                notes.append({
                    'path': str(file_path),
                    'name': file_path.stem,
                    'modified': datetime.fromtimestamp(stat.st_mtime),
                    'size': stat.st_size
                })
        
        return sorted(notes, key=lambda x: x['modified'], reverse=True)
    
    def list_categories(self) -> List[str]:
        notes_dir = self.get_notes_dir()
        categories = []
        if notes_dir.exists():
            for item in notes_dir.iterdir():
                if item.is_dir():
                    categories.append(item.name)
        return sorted(categories)
    
    def download_file(self, url: str, filename: str, subfolder: str = "") -> Path:
        import requests
        downloads_dir = self.get_downloads_dir()
        if subfolder:
            downloads_dir = downloads_dir / subfolder
            downloads_dir.mkdir(exist_ok=True)
        
        file_path = downloads_dir / filename
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        with open(file_path, 'wb') as f:
            shutil.copyfileobj(response.raw, f)
        
        return file_path
    
    def save_file(self, content: bytes, filename: str, subfolder: str = "") -> Path:
        downloads_dir = self.get_downloads_dir()
        if subfolder:
            downloads_dir = downloads_dir / subfolder
            downloads_dir.mkdir(exist_ok=True)
        
        file_path = downloads_dir / filename
        with open(file_path, 'wb') as f:
            f.write(content)
        
        return file_path
    
    def _sanitize_filename(self, filename: str) -> str:
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        return filename.strip()


_file_manager: Optional[FileManager] = None


def get_file_manager(base_dir: Optional[str] = None) -> FileManager:
    global _file_manager
    if _file_manager is None:
        if base_dir is None:
            from ..config import get_settings
            settings = get_settings()
            base_dir = settings.app.data_dir
        _file_manager = FileManager(base_dir)
    return _file_manager

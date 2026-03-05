"""
Content collector for importing content from various sources.
"""
from typing import Optional, List, Dict
from pathlib import Path
import requests
from bs4 import BeautifulSoup


class ContentCollector:
    def __init__(self, note_manager, db):
        self.note_manager = note_manager
        self.db = db
    
    def collect_from_url(self, url: str, category: str = "") -> Dict:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        for script in soup(["script", "style"]):
            script.decompose()
        
        title = soup.title.string.strip() if soup.title else "Untitled"
        
        content_parts = []
        for tag in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p']):
            text = tag.get_text(strip=True)
            if text:
                if tag.name.startswith('h'):
                    level = int(tag.name[1])
                    content_parts.append(f"\n{'#' * level} {text}\n")
                else:
                    content_parts.append(text)
        
        content = '\n'.join(content_parts)
        
        note = self.note_manager.create_note(
            title=title,
            content=content,
            tags=['web-import'],
            category=category
        )
        
        self.db.execute(
            """INSERT INTO documents (title, file_path, file_type, source, metadata)
               VALUES (?, ?, ?, ?, ?)""",
            (title, note.get('path', ''), 'web', url, f'{{"url": "{url}"}}')
        )
        
        return note
    
    def collect_from_file(self, file_path: str, category: str = "") -> Dict:
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        title = path.stem
        
        suffix = path.suffix.lower()
        if suffix == '.pdf':
            content = self._extract_pdf(path)
        elif suffix in ['.docx', '.doc']:
            content = self._extract_docx(path)
        elif suffix in ['.md', '.txt', '.markdown']:
            content = path.read_text(encoding='utf-8')
        else:
            raise ValueError(f"Unsupported file type: {suffix}")
        
        note = self.note_manager.create_note(
            title=title,
            content=content,
            tags=['file-import'],
            category=category
        )
        
        self.db.execute(
            """INSERT INTO documents (title, file_path, file_type, source, metadata)
               VALUES (?, ?, ?, ?, ?)""",
            (title, str(path), suffix, 'file', f'{{"original_path": "{str(path)}"}}')
        )
        
        return note
    
    def _extract_pdf(self, path: Path) -> str:
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        text_parts = []
        for page in reader.pages:
            text_parts.append(page.extract_text())
        return '\n\n'.join(text_parts)
    
    def _extract_docx(self, path: Path) -> str:
        from docx import Document
        doc = Document(str(path))
        return '\n\n'.join([para.text for para in doc.paragraphs if para.text.strip()])
    
    def collect_from_clipboard(self, category: str = "") -> Dict:
        import pyperclip
        content = pyperclip.paste()
        
        if not content:
            raise ValueError("Clipboard is empty")
        
        lines = content.strip().split('\n')
        title = lines[0][:100] if lines else "Clipboard Import"
        
        return self.note_manager.create_note(
            title=title,
            content=content,
            tags=['clipboard-import'],
            category=category
        )

"""
Note management module.
"""
from typing import List, Optional, Dict
from datetime import datetime
from pathlib import Path
import json


class NoteManager:
    def __init__(self, db, file_manager, vector_store):
        self.db = db
        self.file_manager = file_manager
        self.vector_store = vector_store
    
    def create_note(
        self,
        title: str,
        content: str = "",
        tags: List[str] = None,
        category: str = ""
    ) -> Dict:
        file_path = self.file_manager.create_note(title, content, category)
        
        cursor = self.db.execute(
            """INSERT INTO notes (title, content, tags, category)
               VALUES (?, ?, ?, ?)""",
            (title, content, json.dumps(tags or []), category)
        )
        
        note_id = cursor.lastrowid
        
        self._index_note(note_id, title, content, tags or [], category)
        
        return {
            'id': note_id,
            'title': title,
            'content': content,
            'tags': tags or [],
            'category': category,
            'path': str(file_path)
        }
    
    def get_note(self, note_id: int) -> Optional[Dict]:
        return self.db.fetchone(
            "SELECT * FROM notes WHERE id = ?",
            (note_id,)
        )
    
    def update_note(
        self,
        note_id: int,
        title: Optional[str] = None,
        content: Optional[str] = None,
        tags: Optional[List[str]] = None,
        category: Optional[str] = None
    ) -> bool:
        note = self.get_note(note_id)
        if not note:
            return False
        
        updates = []
        params = []
        
        if title is not None:
            updates.append("title = ?")
            params.append(title)
        if content is not None:
            updates.append("content = ?")
            params.append(content)
        if tags is not None:
            updates.append("tags = ?")
            params.append(json.dumps(tags))
        if category is not None:
            updates.append("category = ?")
            params.append(category)
        
        if not updates:
            return False
        
        updates.append("updated_at = CURRENT_TIMESTAMP")
        params.append(note_id)
        
        self.db.execute(
            f"UPDATE notes SET {', '.join(updates)} WHERE id = ?",
            tuple(params)
        )
        
        if note.get('path'):
            new_content = content if content is not None else note['content']
            self.file_manager.update_note(note['path'], new_content)
        
        self._update_note_index(note_id)
        
        return True
    
    def delete_note(self, note_id: int) -> bool:
        note = self.get_note(note_id)
        if not note:
            return False
        
        if note.get('path'):
            self.file_manager.delete_note(note['path'])
        
        self.db.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        
        self.vector_store.delete(
            'notes',
            ids=[str(note_id)]
        )
        
        return True
    
    def list_notes(
        self,
        category: Optional[str] = None,
        tag: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Dict]:
        query = "SELECT * FROM notes WHERE 1=1"
        params = []
        
        if category:
            query += " AND category = ?"
            params.append(category)
        
        if tag:
            query += " AND tags LIKE ?"
            params.append(f'%"{tag}"%')
        
        query += " ORDER BY updated_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        
        notes = self.db.fetchall(query, tuple(params))
        for note in notes:
            if note.get('tags'):
                note['tags'] = json.loads(note['tags'])
        
        return notes
    
    def search_notes(self, query: str, limit: int = 10) -> List[Dict]:
        results = self.vector_store.query(
            'notes',
            query_texts=[query],
            n_results=limit
        )
        
        if not results['ids'][0]:
            return []
        
        note_ids = [int(id_) for id_ in results['ids'][0]]
        placeholders = ','.join('?' * len(note_ids))
        
        notes = self.db.fetchall(
            f"SELECT * FROM notes WHERE id IN ({placeholders})",
            tuple(note_ids)
        )
        
        id_to_note = {note['id']: note for note in notes}
        ordered_notes = []
        for note_id in note_ids:
            if note_id in id_to_note:
                note = id_to_note[note_id]
                if note.get('tags'):
                    note['tags'] = json.loads(note['tags'])
                ordered_notes.append(note)
        
        return ordered_notes
    
    def _index_note(self, note_id: int, title: str, content: str, tags: List[str], category: str):
        from ...ai import get_embedding_service
        embedding_service = get_embedding_service()
        
        if embedding_service:
            text = f"{title}\n{content}"
            embedding = embedding_service.embed_single(text)
            
            self.vector_store.add(
                'notes',
                ids=[str(note_id)],
                documents=[text],
                metadatas=[{
                    'title': title,
                    'tags': json.dumps(tags),
                    'category': category
                }],
                embeddings=[embedding]
            )
        else:
            self.vector_store.add(
                'notes',
                ids=[str(note_id)],
                documents=[f"{title}\n{content}"],
                metadatas=[{
                    'title': title,
                    'tags': json.dumps(tags),
                    'category': category
                }]
            )
    
    def _update_note_index(self, note_id: int):
        note = self.get_note(note_id)
        if note:
            tags = json.loads(note['tags']) if note.get('tags') else []
            self._index_note(
                note_id,
                note['title'],
                note['content'] or '',
                tags,
                note['category'] or ''
            )

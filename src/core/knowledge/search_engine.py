"""
Search engine for unified search across all sources.
"""
from typing import List, Dict, Optional
from dataclasses import dataclass
from enum import Enum


class SearchSource(Enum):
    NOTES = "notes"
    DOCUMENTS = "documents"
    EMAILS = "emails"
    WEB_FILES = "web_files"
    ALL = "all"


@dataclass
class SearchResult:
    source: str
    title: str
    content: str
    score: float
    metadata: Dict


class SearchEngine:
    def __init__(self, vector_store, db):
        self.vector_store = vector_store
        self.db = db
    
    def search(
        self,
        query: str,
        sources: List[SearchSource] = None,
        limit: int = 10
    ) -> List[SearchResult]:
        if sources is None or SearchSource.ALL in sources:
            sources = [SearchSource.NOTES, SearchSource.DOCUMENTS, SearchSource.EMAILS, SearchSource.WEB_FILES]
        
        results = []
        
        if SearchSource.NOTES in sources:
            results.extend(self._search_notes(query, limit))
        
        if SearchSource.DOCUMENTS in sources:
            results.extend(self._search_documents(query, limit))
        
        if SearchSource.EMAILS in sources:
            results.extend(self._search_emails(query, limit))
        
        if SearchSource.WEB_FILES in sources:
            results.extend(self._search_web_files(query, limit))
        
        results.sort(key=lambda x: x.score, reverse=True)
        return results[:limit]
    
    def _search_notes(self, query: str, limit: int) -> List[SearchResult]:
        try:
            vector_results = self.vector_store.query(
                'notes',
                query_texts=[query],
                n_results=limit
            )
            
            results = []
            for i, doc_id in enumerate(vector_results['ids'][0]):
                distance = vector_results['distances'][0][i] if 'distances' in vector_results else 0
                metadata = vector_results['metadatas'][0][i] if 'metadatas' in vector_results else {}
                document = vector_results['documents'][0][i] if 'documents' in vector_results else ""
                
                results.append(SearchResult(
                    source="笔记",
                    title=metadata.get('title', 'Untitled'),
                    content=document[:500],
                    score=1 - distance,
                    metadata=metadata
                ))
            
            return results
        except Exception:
            return []
    
    def _search_documents(self, query: str, limit: int) -> List[SearchResult]:
        db_results = self.db.fetchall(
            """SELECT * FROM documents 
               WHERE title LIKE ? OR metadata LIKE ?
               ORDER BY indexed_at DESC LIMIT ?""",
            (f'%{query}%', f'%{query}%', limit)
        )
        
        return [
            SearchResult(
                source="文档",
                title=doc['title'],
                content="",
                score=0.5,
                metadata={'path': doc['file_path'], 'type': doc['file_type']}
            )
            for doc in db_results
        ]
    
    def _search_emails(self, query: str, limit: int) -> List[SearchResult]:
        db_results = self.db.fetchall(
            """SELECT * FROM emails 
               WHERE subject LIKE ? OR sender LIKE ?
               ORDER BY received_at DESC LIMIT ?""",
            (f'%{query}%', f'%{query}%', limit)
        )
        
        return [
            SearchResult(
                source="邮件",
                title=email['subject'],
                content=f"发件人: {email['sender']}",
                score=0.5,
                metadata={'sender': email['sender'], 'received': email['received_at']}
            )
            for email in db_results
        ]
    
    def _search_web_files(self, query: str, limit: int) -> List[SearchResult]:
        db_results = self.db.fetchall(
            """SELECT * FROM web_files 
               WHERE title LIKE ? OR metadata LIKE ?
               ORDER BY indexed_at DESC LIMIT ?""",
            (f'%{query}%', f'%{query}%', limit)
        )
        
        return [
            SearchResult(
                source=f"外部系统: {file['system_name']}",
                title=file['title'],
                content="",
                score=0.5,
                metadata={'system': file['system_name'], 'path': file['file_path']}
            )
            for file in db_results
        ]

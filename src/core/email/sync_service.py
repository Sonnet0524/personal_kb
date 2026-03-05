"""
Email sync service.
"""
from typing import Optional, List, Dict
from datetime import datetime, timedelta
import threading
import time
import json


class EmailSyncService:
    def __init__(self, email_client, db, file_manager, vector_store):
        self.client = email_client
        self.db = db
        self.file_manager = file_manager
        self.vector_store = vector_store
        self._sync_thread: Optional[threading.Thread] = None
        self._running = False
        self._interval = 300
        self._last_sync: Optional[datetime] = None
    
    def start_auto_sync(self, interval: int = 300):
        self._interval = interval
        self._running = True
        self._sync_thread = threading.Thread(target=self._sync_loop, daemon=True)
        self._sync_thread.start()
    
    def stop_auto_sync(self):
        self._running = False
        if self._sync_thread:
            self._sync_thread.join(timeout=10)
    
    def _sync_loop(self):
        while self._running:
            try:
                self.sync_emails()
            except Exception as e:
                print(f"Email sync error: {e}")
            
            time.sleep(self._interval)
    
    def sync_emails(self, days: int = 30) -> Dict:
        if not self.client.is_token_valid():
            return {'success': False, 'error': 'Not authenticated'}
        
        start_date = datetime.now() - timedelta(days=days)
        filter_query = f"receivedDateTime ge {start_date.isoformat()}Z"
        
        messages = self.client.get_messages(filter_query=filter_query, top=100)
        
        new_count = 0
        attachment_count = 0
        
        for msg in messages:
            existing = self.db.fetchone(
                "SELECT id FROM emails WHERE message_id = ?",
                (msg['id'],)
            )
            
            if existing:
                continue
            
            has_attachments = msg.get('hasAttachments', False)
            
            cursor = self.db.execute(
                """INSERT INTO emails 
                   (message_id, subject, sender, recipients, received_at, has_attachments)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    msg['id'],
                    msg.get('subject', ''),
                    msg.get('from', {}).get('emailAddress', {}).get('address', ''),
                    json.dumps([r['emailAddress']['address'] for r in msg.get('toRecipients', [])]),
                    msg.get('receivedDateTime', ''),
                    1 if has_attachments else 0
                )
            )
            
            email_id = cursor.lastrowid
            new_count += 1
            
            if has_attachments:
                attachments = self.client.get_attachments(msg['id'])
                for att in attachments:
                    if att.get('contentType', '').startswith('application/'):
                        try:
                            content = self.client.download_attachment(msg['id'], att['id'])
                            file_path = self.file_manager.save_file(
                                content,
                                att['name'],
                                subfolder='email_attachments'
                            )
                            
                            self.db.execute(
                                """INSERT INTO attachments 
                                   (email_id, filename, file_path, file_type)
                                   VALUES (?, ?, ?, ?)""",
                                (email_id, att['name'], str(file_path), att.get('contentType', ''))
                            )
                            
                            attachment_count += 1
                        except Exception as e:
                            print(f"Failed to download attachment {att['name']}: {e}")
        
        self._last_sync = datetime.now()
        
        return {
            'success': True,
            'new_emails': new_count,
            'attachments': attachment_count,
            'last_sync': self._last_sync.isoformat()
        }
    
    def search_emails(self, query: str, limit: int = 20) -> List[Dict]:
        if not self.client.is_token_valid():
            return []
        
        try:
            messages = self.client.search_messages(query, top=limit)
            return messages
        except Exception:
            return self._search_local_emails(query, limit)
    
    def _search_local_emails(self, query: str, limit: int) -> List[Dict]:
        results = self.db.fetchall(
            """SELECT * FROM emails 
               WHERE subject LIKE ? OR sender LIKE ?
               ORDER BY received_at DESC LIMIT ?""",
            (f'%{query}%', f'%{query}%', limit)
        )
        return results
    
    def get_sync_status(self) -> Dict:
        return {
            'running': self._running,
            'interval': self._interval,
            'last_sync': self._last_sync.isoformat() if self._last_sync else None
        }

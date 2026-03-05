"""
Outlook/Exchange email client using Microsoft Graph API.
"""
from typing import List, Optional, Dict
import requests
from datetime import datetime
import json


class OutlookClient:
    def __init__(self, client_id: str, tenant_id: str):
        self.client_id = client_id
        self.tenant_id = tenant_id
        self.access_token = None
        self.token_expires = None
    
    def authenticate(self, username: str, password: str) -> bool:
        token_url = f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/v2.0/token"
        
        data = {
            'client_id': self.client_id,
            'scope': 'https://graph.microsoft.com/.default',
            'username': username,
            'password': password,
            'grant_type': 'password'
        }
        
        response = requests.post(token_url, data=data)
        
        if response.status_code == 200:
            token_data = response.json()
            self.access_token = token_data['access_token']
            self.token_expires = datetime.now().timestamp() + token_data['expires_in']
            return True
        
        return False
    
    def authenticate_device_code(self) -> Dict:
        device_code_url = f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/v2.0/devicecode"
        
        data = {
            'client_id': self.client_id,
            'scope': 'https://graph.microsoft.com/.default offline_access'
        }
        
        response = requests.post(device_code_url, data=data)
        return response.json()
    
    def check_device_auth(self, device_code: str) -> bool:
        token_url = f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/v2.0/token"
        
        data = {
            'client_id': self.client_id,
            'grant_type': 'urn:ietf:params:oauth:grant-type:device_code',
            'device_code': device_code
        }
        
        response = requests.post(token_url, data=data)
        
        if response.status_code == 200:
            token_data = response.json()
            self.access_token = token_data['access_token']
            self.token_expires = datetime.now().timestamp() + token_data['expires_in']
            return True
        
        return False
    
    def _get_headers(self) -> Dict:
        if not self.access_token:
            raise Exception("Not authenticated")
        
        return {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json'
        }
    
    def get_messages(
        self,
        folder: str = 'inbox',
        top: int = 50,
        skip: int = 0,
        filter_query: str = None
    ) -> List[Dict]:
        url = f"https://graph.microsoft.com/v1.0/me/mailFolders/{folder}/messages"
        
        params = {
            '$top': top,
            '$skip': skip,
            '$orderby': 'receivedDateTime desc'
        }
        
        if filter_query:
            params['$filter'] = filter_query
        
        response = requests.get(url, headers=self._get_headers(), params=params)
        response.raise_for_status()
        
        return response.json().get('value', [])
    
    def get_message(self, message_id: str) -> Dict:
        url = f"https://graph.microsoft.com/v1.0/me/messages/{message_id}"
        
        response = requests.get(url, headers=self._get_headers())
        response.raise_for_status()
        
        return response.json()
    
    def get_attachments(self, message_id: str) -> List[Dict]:
        url = f"https://graph.microsoft.com/v1.0/me/messages/{message_id}/attachments"
        
        response = requests.get(url, headers=self._get_headers())
        response.raise_for_status()
        
        return response.json().get('value', [])
    
    def download_attachment(self, message_id: str, attachment_id: str) -> bytes:
        url = f"https://graph.microsoft.com/v1.0/me/messages/{message_id}/attachments/{attachment_id}/$value"
        
        response = requests.get(url, headers=self._get_headers())
        response.raise_for_status()
        
        return response.content
    
    def search_messages(self, query: str, top: int = 50) -> List[Dict]:
        url = f"https://graph.microsoft.com/v1.0/me/messages"
        
        params = {
            '$search': f'"{query}"',
            '$top': top
        }
        
        response = requests.get(url, headers=self._get_headers(), params=params)
        response.raise_for_status()
        
        return response.json().get('value', [])
    
    def is_token_valid(self) -> bool:
        if not self.access_token or not self.token_expires:
            return False
        return datetime.now().timestamp() < self.token_expires

# utils/chat_history.py

import json
import os
from datetime import datetime

class ChatHistoryManager:
    """Manages chat history storage and retrieval"""
    
    def __init__(self, storage_file="data/chat_history.json"):
        self.storage_file = storage_file
        self.ensure_storage_directory()
        
    def ensure_storage_directory(self):
        """Create data directory if it doesn't exist"""
        os.makedirs(os.path.dirname(self.storage_file), exist_ok=True)
        
    def save_chat(self, chat_data):
        """Save a chat session to history"""
        try:
            # Load existing history
            history = self.load_all_chats()
            
            # Add timestamp
            chat_data["timestamp"] = datetime.now().isoformat()
            chat_data["id"] = len(history) + 1
            
            # Append new chat
            history.append(chat_data)
            
            # Save to file
            with open(self.storage_file, 'w') as f:
                json.dump(history, f, indent=2)
                
            return True
        except Exception as e:
            print(f"Error saving chat: {e}")
            return False
    
    def load_all_chats(self):
        """Load all chat sessions from history"""
        try:
            if os.path.exists(self.storage_file):
                with open(self.storage_file, 'r') as f:
                    return json.load(f)
            return []
        except Exception as e:
            print(f"Error loading chats: {e}")
            return []
    
    def load_chat(self, chat_id):
        """Load a specific chat session by ID"""
        history = self.load_all_chats()
        for chat in history:
            if chat.get("id") == chat_id:
                return chat
        return None
    
    def delete_chat(self, chat_id):
        """Delete a specific chat session"""
        history = self.load_all_chats()
        history = [chat for chat in history if chat.get("id") != chat_id]
        
        with open(self.storage_file, 'w') as f:
            json.dump(history, f, indent=2)
        
        return True
    
    def clear_all_chats(self):
        """Clear all chat history"""
        with open(self.storage_file, 'w') as f:
            json.dump([], f)
        return True
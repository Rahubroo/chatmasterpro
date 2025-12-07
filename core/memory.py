"""
Memory Manager - conversation history with file-based persistence
Saves chats to JSON files so we have context across sessions
"""

import json
import os
from datetime import datetime
from pathlib import Path
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.messages import HumanMessage, AIMessage


class MemoryManager:
    """
    Handles conversation memory
    - In-memory for current session (fast)
    - File-based for persistence (survives restart)
    """
    
    def __init__(self, sessions_dir="data/sessions"):
        self.sessions_dir = Path(sessions_dir)
        self.sessions_dir.mkdir(parents=True, exist_ok=True)
        
        # In-memory store: {session_id: ChatMessageHistory}
        self.store = {}
        # Metadata: {session_id: {created_at, model, etc}}
        self.metadata = {}
    
    def get_session_history(self, session_id):
        """Get or create history for a session"""
        if session_id not in self.store:
            # Try loading from file first
            if self._file_exists(session_id):
                self.load_session(session_id)
            else:
                self.store[session_id] = ChatMessageHistory()
                self.metadata[session_id] = {
                    "created_at": datetime.now().isoformat(),
                    "message_count": 0
                }
        return self.store[session_id]
    
    def add_user_message(self, session_id, content):
        """Add user message to history"""
        history = self.get_session_history(session_id)
        history.add_user_message(content)
        self._update_count(session_id)
    
    def add_ai_message(self, session_id, content):
        """Add AI response to history"""
        history = self.get_session_history(session_id)
        history.add_ai_message(content)
        self._update_count(session_id)
    
    def get_messages(self, session_id):
        """Get all messages for a session"""
        history = self.get_session_history(session_id)
        return history.messages
    
    def get_messages_as_dicts(self, session_id):
        """Get messages as list of dicts (for display/export)"""
        messages = self.get_messages(session_id)
        return [
            {
                "role": "user" if isinstance(m, HumanMessage) else "assistant",
                "content": m.content
            }
            for m in messages
        ]
    
    def clear_session(self, session_id):
        """Clear messages but keep session"""
        if session_id in self.store:
            self.store[session_id].clear()
            self.metadata[session_id]["message_count"] = 0
    
    def delete_session(self, session_id):
        """Delete session completely"""
        if session_id in self.store:
            del self.store[session_id]
        if session_id in self.metadata:
            del self.metadata[session_id]
        
        filepath = self._get_filepath(session_id)
        if filepath.exists():
            filepath.unlink()
    
    # --- File Operations ---
    
    def save_session(self, session_id):
        """Save session to JSON file"""
        if session_id not in self.store:
            return None
        
        messages = self.get_messages_as_dicts(session_id)
        meta = self.metadata.get(session_id, {})
        
        data = {
            "session_id": session_id,
            "saved_at": datetime.now().isoformat(),
            "metadata": meta,
            "messages": messages
        }
        
        filepath = self._get_filepath(session_id)
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        
        return str(filepath)
    
    def load_session(self, session_id):
        """Load session from JSON file"""
        filepath = self._get_filepath(session_id)
        
        if not filepath.exists():
            return False
        
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        # Recreate history
        self.store[session_id] = ChatMessageHistory()
        self.metadata[session_id] = data.get("metadata", {})
        
        for msg in data.get("messages", []):
            if msg["role"] == "user":
                self.store[session_id].add_user_message(msg["content"])
            else:
                self.store[session_id].add_ai_message(msg["content"])
        
        return True
    
    def list_saved_sessions(self):
        """List all saved session files"""
        sessions = []
        for f in self.sessions_dir.glob("*.json"):
            try:
                with open(f, 'r') as file:
                    data = json.load(file)
                sessions.append({
                    "session_id": data.get("session_id", f.stem),
                    "saved_at": data.get("saved_at"),
                    "message_count": len(data.get("messages", []))
                })
            except:
                pass
        
        # Sort by date, newest first
        sessions.sort(key=lambda x: x.get("saved_at", ""), reverse=True)
        return sessions
    
    # --- Helpers ---
    
    def _get_filepath(self, session_id):
        return self.sessions_dir / f"{session_id}.json"
    
    def _file_exists(self, session_id):
        return self._get_filepath(session_id).exists()
    
    def _update_count(self, session_id):
        if session_id in self.metadata:
            messages = self.get_messages(session_id)
            self.metadata[session_id]["message_count"] = len(messages)

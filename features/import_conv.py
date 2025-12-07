"""
Import Manager - import conversations from JSON/CSV files
"""

import json
import csv
from pathlib import Path


class ImportManager:
    """
    Import conversations from exported files
    """
    
    def import_from_json(self, filepath):
        """
        Import from JSON file
        
        Args:
            filepath: path to JSON file
        
        Returns:
            tuple of (messages_list, metadata_dict)
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        messages = data.get("messages", [])
        metadata = {
            "session_id": data.get("session_id"),
            "exported_at": data.get("exported_at"),
            "original_metadata": data.get("metadata", {})
        }
        
        return messages, metadata
    
    def import_from_json_string(self, json_string):
        """
        Import from JSON string (for file upload)
        
        Args:
            json_string: JSON as string
        
        Returns:
            tuple of (messages_list, metadata_dict)
        """
        data = json.loads(json_string)
        
        messages = data.get("messages", [])
        metadata = {
            "session_id": data.get("session_id"),
            "exported_at": data.get("exported_at"),
            "original_metadata": data.get("metadata", {})
        }
        
        return messages, metadata
    
    def import_from_csv(self, filepath):
        """
        Import from CSV file
        Expects columns: Index, Role, Content
        """
        messages = []
        
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                messages.append({
                    "role": row.get("Role", "user").lower(),
                    "content": row.get("Content", "")
                })
        
        return messages, {"source": "csv"}
    
    def import_from_csv_string(self, csv_string):
        """
        Import from CSV string (for file upload)
        """
        import io
        messages = []
        
        reader = csv.DictReader(io.StringIO(csv_string))
        for row in reader:
            messages.append({
                "role": row.get("Role", "user").lower(),
                "content": row.get("Content", "")
            })
        
        return messages, {"source": "csv"}
    
    def detect_format(self, filename):
        """Detect file format from extension"""
        ext = Path(filename).suffix.lower()
        if ext == ".json":
            return "json"
        elif ext == ".csv":
            return "csv"
        else:
            return None

"""
Export Manager - export conversations to JSON, CSV, TXT
"""

import json
import csv
from datetime import datetime
from pathlib import Path


class ExportManager:
    """
    Export conversations to different formats
    """
    
    def __init__(self, exports_dir="data/exports"):
        self.exports_dir = Path(exports_dir)
        self.exports_dir.mkdir(parents=True, exist_ok=True)
    
    def export_json(self, messages, session_id, metadata=None):
        """
        Export to JSON format
        
        Args:
            messages: list of message dicts [{role, content}, ...]
            session_id: session identifier
            metadata: optional dict with model, temperature, etc.
        
        Returns:
            filepath of exported file
        """
        data = {
            "session_id": session_id,
            "exported_at": datetime.now().isoformat(),
            "total_messages": len(messages),
            "metadata": metadata or {},
            "messages": messages
        }
        
        filename = f"chat_{session_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = self.exports_dir / filename
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        
        return str(filepath)
    
    def export_csv(self, messages, session_id):
        """
        Export to CSV format
        Good for opening in Excel/Sheets
        """
        filename = f"chat_{session_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = self.exports_dir / filename
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["Index", "Role", "Content"])
            
            for i, msg in enumerate(messages, 1):
                writer.writerow([i, msg["role"], msg["content"]])
        
        return str(filepath)
    
    def export_txt(self, messages, session_id):
        """
        Export to plain text
        Human readable format
        """
        filename = f"chat_{session_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        filepath = self.exports_dir / filename
        
        lines = []
        lines.append("=" * 60)
        lines.append("CHATMASTER PRO - CONVERSATION EXPORT")
        lines.append("=" * 60)
        lines.append(f"Session: {session_id}")
        lines.append(f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"Messages: {len(messages)}")
        lines.append("=" * 60)
        lines.append("")
        
        for i, msg in enumerate(messages, 1):
            role = "USER" if msg["role"] == "user" else "ASSISTANT"
            lines.append(f"[{i}] {role}:")
            lines.append(msg["content"])
            lines.append("-" * 40)
            lines.append("")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("\n".join(lines))
        
        return str(filepath)
    
    def get_export_data(self, messages, session_id, format_type, metadata=None):
        """
        Get export data as string (for download button)
        
        Returns:
            tuple of (data_string, filename, mime_type)
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if format_type == "json":
            data = {
                "session_id": session_id,
                "exported_at": datetime.now().isoformat(),
                "total_messages": len(messages),
                "metadata": metadata or {},
                "messages": messages
            }
            return (
                json.dumps(data, indent=2),
                f"chat_{session_id}_{timestamp}.json",
                "application/json"
            )
        
        elif format_type == "csv":
            import io
            output = io.StringIO()
            writer = csv.writer(output)
            writer.writerow(["Index", "Role", "Content"])
            for i, msg in enumerate(messages, 1):
                writer.writerow([i, msg["role"], msg["content"]])
            return (
                output.getvalue(),
                f"chat_{session_id}_{timestamp}.csv",
                "text/csv"
            )
        
        elif format_type == "txt":
            lines = []
            lines.append(f"Chat Export - {session_id}")
            lines.append(f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
            lines.append("=" * 40)
            lines.append("")
            for i, msg in enumerate(messages, 1):
                role = "User" if msg["role"] == "user" else "Assistant"
                lines.append(f"{role}: {msg['content']}")
                lines.append("")
            return (
                "\n".join(lines),
                f"chat_{session_id}_{timestamp}.txt",
                "text/plain"
            )

"""
Prompt Manager - load, save, edit prompt templates
"""

import json
from pathlib import Path


class PromptManager:
    """
    Manages prompt templates from JSON file
    Supports loading, editing, and saving prompts
    """
    
    def __init__(self, prompts_file="config/prompts.json"):
        self.prompts_file = Path(prompts_file)
        self.prompts = {}
        self.categories = []
        self.load_prompts()
    
    def load_prompts(self):
        """Load prompts from JSON file"""
        if self.prompts_file.exists():
            with open(self.prompts_file, 'r') as f:
                data = json.load(f)
            self.prompts = data.get("prompts", {})
            self.categories = data.get("categories", [])
        else:
            # Default if file doesn't exist
            self.prompts = {
                "general": {
                    "name": "General Assistant",
                    "system_prompt": "You are a helpful assistant.",
                    "category": "General"
                }
            }
            self.categories = ["General"]
    
    def save_prompts(self):
        """Save prompts back to JSON file"""
        data = {
            "prompts": self.prompts,
            "categories": self.categories
        }
        
        # Make sure directory exists
        self.prompts_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.prompts_file, 'w') as f:
            json.dump(data, f, indent=4)
    
    def get_prompt(self, prompt_key):
        """Get a specific prompt by key"""
        return self.prompts.get(prompt_key, {})
    
    def get_system_prompt(self, prompt_key):
        """Get just the system prompt text"""
        prompt = self.get_prompt(prompt_key)
        return prompt.get("system_prompt", "You are a helpful assistant.")
    
    def get_all_prompts(self):
        """Get all prompts"""
        return self.prompts
    
    def get_prompt_names(self):
        """Get list of (key, name) tuples for dropdown"""
        return [(key, p["name"]) for key, p in self.prompts.items()]
    
    def get_prompts_by_category(self, category):
        """Filter prompts by category"""
        return {
            k: v for k, v in self.prompts.items()
            if v.get("category") == category
        }
    
    def add_prompt(self, key, name, system_prompt, category="General"):
        """Add a new prompt template"""
        self.prompts[key] = {
            "name": name,
            "system_prompt": system_prompt,
            "category": category
        }
        
        # Add category if new
        if category not in self.categories:
            self.categories.append(category)
        
        self.save_prompts()
    
    def update_prompt(self, key, name=None, system_prompt=None, category=None):
        """Update an existing prompt"""
        if key not in self.prompts:
            return False
        
        if name:
            self.prompts[key]["name"] = name
        if system_prompt:
            self.prompts[key]["system_prompt"] = system_prompt
        if category:
            self.prompts[key]["category"] = category
            if category not in self.categories:
                self.categories.append(category)
        
        self.save_prompts()
        return True
    
    def delete_prompt(self, key):
        """Delete a prompt"""
        if key in self.prompts:
            del self.prompts[key]
            self.save_prompts()
            return True
        return False

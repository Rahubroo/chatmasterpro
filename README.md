# ChatMaster Pro

Multi-model AI chat application with memory, editable prompt templates, and conversation export/import.

## Features

- **Multi-Model Selection**: GPT-4o, GPT-4o-mini, Claude, Llama, Gemini, local models via Ollama
- **Editable Prompt Templates**: Pre-built prompts you can edit from the UI
- **Conversation Memory**: Chat history saved to JSON files, persists across sessions
- **Export/Import**: Save chats as JSON, CSV, or TXT; import previous conversations
- **Session Management**: Multiple sessions, save/load, clear history

## Setup

### 1. Create virtual environment
```bash
cd chatmaster_pro
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure API keys
```bash
cp .env.example .env
# Edit .env and add your API keys
```

### 4. Run the app
```bash
streamlit run ui/app.py
```

App opens at http://localhost:8501

## Project Structure

```
chatmaster_pro/
├── config/
│   ├── settings.py      # Models, API keys, defaults
│   └── prompts.json     # Editable prompt templates
├── core/
│   ├── models.py        # Multi-provider model manager
│   ├── memory.py        # Conversation history + file persistence
│   └── chains.py        # LangChain chain setup
├── features/
│   ├── prompts.py       # Prompt template manager
│   ├── export.py        # Export to JSON/CSV/TXT
│   └── import_conv.py   # Import conversations
├── ui/
│   └── app.py           # Main Streamlit application
├── utils/
│   └── helpers.py       # Utility functions
├── data/
│   ├── sessions/        # Saved conversation files
│   └── exports/         # Exported files
├── requirements.txt
├── .env.example
└── README.md
```

## API Keys

**OpenAI** (required for GPT models):
- https://platform.openai.com/api-keys

**OpenRouter** (optional, for Claude/Gemini/Llama):
- https://openrouter.ai/keys

**Ollama** (optional, for local models):
- Install from https://ollama.com
- Run: `ollama pull mistral` or `ollama pull llama3.2`

## Usage

1. Select a model from the dropdown
2. Choose or edit a prompt template
3. Start chatting
4. Save session to preserve history
5. Export for backup or sharing
6. Import to resume previous conversations

## Concepts Covered

- LangChain: Prompts, Chains, Memory, Runnables
- Streamlit: Session state, Chat interface, File handling
- Multi-provider LLM integration
- JSON/CSV file operations
- Modular Python project structure

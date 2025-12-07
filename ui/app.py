"""
ChatMaster Pro - Main Streamlit Application
Multi-model chat with memory, prompt templates, export/import
"""

import streamlit as st
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.models import get_model, get_available_models, get_model_info
from core.memory import MemoryManager
from core.chains import create_chain_with_memory, invoke_chain
from features.prompts import PromptManager
from features.export import ExportManager
from features.import_conv import ImportManager
from utils.helpers import generate_session_id, format_timestamp, truncate_text

# Page config
st.set_page_config(
    page_title="ChatMaster Pro",
    page_icon="🤖",
    layout="wide"
)

# Initialize managers (cached so they persist)
@st.cache_resource
def get_memory_manager():
    return MemoryManager()

@st.cache_resource
def get_prompt_manager():
    return PromptManager()

@st.cache_resource
def get_export_manager():
    return ExportManager()

@st.cache_resource
def get_import_manager():
    return ImportManager()

memory_mgr = get_memory_manager()
prompt_mgr = get_prompt_manager()
export_mgr = get_export_manager()
import_mgr = get_import_manager()

# Session state initialization
if "session_id" not in st.session_state:
    st.session_state.session_id = generate_session_id()

if "messages" not in st.session_state:
    st.session_state.messages = []

if "current_model" not in st.session_state:
    st.session_state.current_model = "gpt-4o-mini"

if "current_prompt" not in st.session_state:
    st.session_state.current_prompt = "general"

if "temperature" not in st.session_state:
    st.session_state.temperature = 0.7

# Title
st.title("🤖 ChatMaster Pro")

# Sidebar
with st.sidebar:
    st.header("Settings")
    
    # Model Selection
    st.subheader("Model")
    models = get_available_models()
    model_keys = [m[0] for m in models]
    model_names = [m[1] for m in models]
    
    selected_idx = model_keys.index(st.session_state.current_model) if st.session_state.current_model in model_keys else 0
    
    selected_model = st.selectbox(
        "Choose Model",
        options=model_keys,
        format_func=lambda x: dict(models)[x],
        index=selected_idx
    )
    st.session_state.current_model = selected_model
    
    # Show model info
    model_info = get_model_info(selected_model)
    st.caption(f"{model_info.get('description', '')}")
    if model_info.get('input_price', 0) > 0:
        st.caption(f"💰 ${model_info['input_price']}/{model_info['output_price']} per 1M tokens")
    else:
        st.caption("💰 FREE (local)")
    
    st.divider()
    
    # Prompt Template Selection
    st.subheader("Prompt Template")
    prompts = prompt_mgr.get_prompt_names()
    prompt_keys = [p[0] for p in prompts]
    prompt_names = [p[1] for p in prompts]
    
    selected_prompt = st.selectbox(
        "Choose Personality",
        options=prompt_keys,
        format_func=lambda x: dict(prompts)[x],
        index=prompt_keys.index(st.session_state.current_prompt) if st.session_state.current_prompt in prompt_keys else 0
    )
    st.session_state.current_prompt = selected_prompt
    
    # Edit prompt toggle
    with st.expander("Edit Prompt"):
        current_prompt_data = prompt_mgr.get_prompt(selected_prompt)
        
        edit_name = st.text_input("Name", value=current_prompt_data.get("name", ""))
        edit_system = st.text_area(
            "System Prompt", 
            value=current_prompt_data.get("system_prompt", ""),
            height=150
        )
        edit_category = st.text_input("Category", value=current_prompt_data.get("category", "General"))
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Save Changes"):
                prompt_mgr.update_prompt(
                    selected_prompt,
                    name=edit_name,
                    system_prompt=edit_system,
                    category=edit_category
                )
                st.success("Saved!")
                st.rerun()
        
        with col2:
            if st.button("Reset"):
                st.rerun()
    
    # Add new prompt
    with st.expander("Add New Prompt"):
        new_key = st.text_input("Key (no spaces)", key="new_key")
        new_name = st.text_input("Display Name", key="new_name")
        new_system = st.text_area("System Prompt", key="new_system", height=100)
        new_category = st.text_input("Category", value="Custom", key="new_cat")
        
        if st.button("Add Prompt"):
            if new_key and new_name and new_system:
                prompt_mgr.add_prompt(new_key, new_name, new_system, new_category)
                st.success(f"Added: {new_name}")
                st.rerun()
            else:
                st.error("Fill all fields")
    
    st.divider()
    
    # Temperature
    st.subheader("Temperature")
    st.session_state.temperature = st.slider(
        "Creativity",
        min_value=0.0,
        max_value=2.0,
        value=st.session_state.temperature,
        step=0.1,
        help="0 = focused, 2 = creative"
    )
    
    st.divider()
    
    # Session Management
    st.subheader("Session")
    st.caption(f"Current: {st.session_state.session_id[:20]}...")
    
    # New session
    if st.button("New Chat"):
        st.session_state.session_id = generate_session_id()
        st.session_state.messages = []
        st.rerun()
    
    # Clear current
    if st.button("Clear History"):
        memory_mgr.clear_session(st.session_state.session_id)
        st.session_state.messages = []
        st.rerun()
    
    # Save session
    if st.button("Save Session"):
        # Sync messages to memory
        memory_mgr.clear_session(st.session_state.session_id)
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                memory_mgr.add_user_message(st.session_state.session_id, msg["content"])
            else:
                memory_mgr.add_ai_message(st.session_state.session_id, msg["content"])
        
        filepath = memory_mgr.save_session(st.session_state.session_id)
        st.success(f"Saved!")
    
    # Load previous sessions
    with st.expander("Load Previous Session"):
        saved = memory_mgr.list_saved_sessions()
        if saved:
            for s in saved[:10]:  # Show last 10
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.caption(f"{s['session_id'][:15]}... ({s['message_count']} msgs)")
                with col2:
                    if st.button("Load", key=f"load_{s['session_id']}"):
                        memory_mgr.load_session(s['session_id'])
                        st.session_state.session_id = s['session_id']
                        st.session_state.messages = memory_mgr.get_messages_as_dicts(s['session_id'])
                        st.rerun()
        else:
            st.caption("No saved sessions")
    
    st.divider()
    
    # Export
    st.subheader("Export")
    if st.session_state.messages:
        export_format = st.selectbox("Format", ["json", "csv", "txt"])
        
        data, filename, mime = export_mgr.get_export_data(
            st.session_state.messages,
            st.session_state.session_id,
            export_format,
            metadata={"model": st.session_state.current_model}
        )
        
        st.download_button(
            label=f"Download {export_format.upper()}",
            data=data,
            file_name=filename,
            mime=mime
        )
    else:
        st.caption("No messages to export")
    
    # Import
    st.subheader("Import")
    uploaded = st.file_uploader("Upload conversation", type=["json", "csv"])
    if uploaded:
        try:
            content = uploaded.read().decode('utf-8')
            file_format = import_mgr.detect_format(uploaded.name)
            
            if file_format == "json":
                messages, meta = import_mgr.import_from_json_string(content)
            elif file_format == "csv":
                messages, meta = import_mgr.import_from_csv_string(content)
            else:
                st.error("Unknown format")
                messages = None
            
            if messages:
                st.session_state.messages = messages
                st.session_state.session_id = generate_session_id()
                st.success(f"Imported {len(messages)} messages")
                st.rerun()
        except Exception as e:
            st.error(f"Import failed: {e}")

# Main chat area
# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Chat input
if user_input := st.chat_input("Type your message..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)
    
    # Get AI response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                # Get current settings
                system_prompt = prompt_mgr.get_system_prompt(st.session_state.current_prompt)
                
                # Create model
                llm = get_model(st.session_state.current_model, st.session_state.temperature)
                
                # Create chain with memory
                chain = create_chain_with_memory(
                    llm, 
                    system_prompt, 
                    memory_mgr, 
                    st.session_state.session_id
                )
                
                # Get response
                response = invoke_chain(chain, user_input, st.session_state.session_id)
                
                # Display
                st.write(response)
                
                # Save to session state
                st.session_state.messages.append({"role": "assistant", "content": response})
                
            except Exception as e:
                st.error(f"Error: {e}")
                st.info("Check your API keys in .env file")

# Footer
st.divider()
col1, col2, col3 = st.columns(3)
with col1:
    st.caption(f"Model: {st.session_state.current_model}")
with col2:
    st.caption(f"Template: {dict(prompt_mgr.get_prompt_names()).get(st.session_state.current_prompt, 'Unknown')}")
with col3:
    st.caption(f"Messages: {len(st.session_state.messages)}")

#!/bin/bash
# Quick start script for ChatMaster Pro

echo "Starting ChatMaster Pro..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env from template..."
    cp .env.example .env
    echo "Please edit .env and add your API keys"
fi

# Create data directories if needed
mkdir -p data/sessions data/exports

# Run the app
streamlit run ui/app.py

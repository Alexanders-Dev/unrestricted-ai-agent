# Installation Instructions

## Quick Install

Open PowerShell or Command Prompt and run:

```powershell
# Navigate to the project directory
cd C:\Users\WinKal\Documents\AI\unrestricted_ai_agent

# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run app.py
```

## Step-by-Step

### 1. Open Terminal
Open PowerShell or Command Prompt

### 2. Navigate to Project Directory
```powershell
cd C:\Users\WinKal\Documents\AI\unrestricted_ai_agent
```

### 3. Install Dependencies
```powershell
pip install -r requirements.txt
```

This will install:
- langchain and langchain-ollama (for AI agent)
- streamlit (for web interface)
- ollama (for local models)
- duckduckgo-search (for web search)
- And other required packages

### 4. Install Ollama (if not already installed)
Download from: https://ollama.com/download
Or use: `winget install Ollama.Ollama`

### 5. Pull Your Model
```powershell
ollama pull neonshark/dolphin-2.8-mistral-7b-v02-q4_k_s
```

If that doesn't work, try:
```powershell
ollama pull dolphin-mistral
```

### 6. Start Ollama (if not running)
Ollama usually starts automatically, but you can verify:
```powershell
ollama serve
```

### 7. Run the Application
```powershell
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Troubleshooting

### "pip: command not found"
- Make sure Python is installed and in PATH
- Try: `python -m pip install -r requirements.txt`

### "streamlit: command not found"
- Make sure dependencies are installed: `pip install -r requirements.txt`
- Try: `python -m streamlit run app.py`

### "Cannot connect to Ollama"
- Make sure Ollama is installed and running
- Check: `ollama serve`
- Verify model is pulled: `ollama list`

### Permission Errors
- Try: `pip install --user -r requirements.txt`
- Or run PowerShell as Administrator

## Alternative: Use Python Module Syntax

If commands don't work, try:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```


# Troubleshooting Guide

## Common Issues and Solutions

### Issue: "Repository Not Found" or "401 Client Error" when using Ollama

**Problem:** The agent is trying to use HuggingFace instead of Ollama.

**Solution:**
1. Make sure your `.env` file has:
   ```env
   LLM_PROVIDER=ollama
   LLM_MODEL=neonshark/dolphin-2.8-mistral-7b-v02-q4_k_s
   ```

2. In the Streamlit sidebar, ensure "Provider" is set to "ollama" (not "huggingface")

3. Make sure Ollama is running:
   ```bash
   ollama serve
   ```

4. Pull your model:
   ```bash
   ollama pull neonshark/dolphin-2.8-mistral-7b-v02-q4_k_s
   ```

### Issue: "Cannot connect to Ollama"

**Solution:**
1. Start Ollama: `ollama serve`
2. Check if it's running: Open http://localhost:11434 in your browser
3. Verify the base URL in `.env` matches: `BASE_URL=http://localhost:11434`

### Issue: "Model not found" in Ollama

**Solution:**
1. List available models: `ollama list`
2. Pull the model: `ollama pull <model-name>`
3. If the exact model name doesn't work, try:
   ```bash
   ollama pull dolphin-mistral
   ```
   Then update `.env` with: `LLM_MODEL=dolphin-mistral`

### Issue: DuckDuckGo Search Warning

**Solution:**
The warning is harmless, but to fix it:
```bash
pip install ddgs
```

The code now uses the new `ddgs` package automatically.

### Issue: LangChain Memory Deprecation Warning

**Solution:**
This is a warning from LangChain about future changes. It doesn't affect functionality. The code will be updated when LangChain releases the new API.

### Issue: Agent tries wrong provider

**Solution:**
1. Check the Streamlit sidebar - make sure "Provider" is set correctly
2. Check your `.env` file - ensure `LLM_PROVIDER=ollama`
3. Restart the Streamlit app after changing provider

## Quick Fixes

### Reset Configuration
1. Stop the Streamlit app (Ctrl+C)
2. Edit `.env` file to set correct provider
3. Restart: `streamlit run app.py`

### Verify Ollama Setup
```bash
# Check if Ollama is installed
ollama --version

# Check if Ollama is running
curl http://localhost:11434/api/tags

# List available models
ollama list

# Pull a model
ollama pull dolphin-mistral
```

### Test Ollama Connection
```python
from langchain_ollama import ChatOllama
llm = ChatOllama(model="dolphin-mistral")
print(llm.invoke("Hello"))
```

## Still Having Issues?

1. Check the error message carefully - it usually tells you what's wrong
2. Verify your `.env` file settings
3. Make sure all dependencies are installed: `pip install -r requirements.txt`
4. Check that Ollama is running and the model is pulled
5. Try a simpler model name like `dolphin-mistral` instead of the full path


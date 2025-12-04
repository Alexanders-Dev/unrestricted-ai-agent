# Ollama Setup Guide

This project now supports local models via Ollama! The default model is `neonshark/dolphin-2.8-mistral-7b-v02-q4_k_s`.

## Quick Setup

### 1. Install Ollama

**Windows:**
- Download from https://ollama.com/download
- Run the installer
- Ollama will start automatically

**Linux/Mac:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

### 2. Pull the Model

Open a terminal and run:

```bash
ollama pull neonshark/dolphin-2.8-mistral-7b-v02-q4_k_s
```

If that exact model name doesn't work, try:
```bash
ollama pull dolphin-mistral
```

Or search for available models:
```bash
ollama list
```

### 3. Verify Ollama is Running

Check if Ollama is running:
```bash
ollama serve
```

Or test with:
```bash
ollama run dolphin-mistral "Hello, how are you?"
```

### 4. Run the Agent

The agent is already configured to use Ollama by default. Just run:

```bash
streamlit run app.py
```

## Configuration

The `.env` file is already configured with:
- `LLM_PROVIDER=ollama`
- `LLM_MODEL=neonshark/dolphin-2.8-mistral-7b-v02-q4_k_s`
- `BASE_URL=http://localhost:11434`

You can change these in the `.env` file or in the Streamlit sidebar.

## Using Different Models

To use a different Ollama model:

1. Pull the model:
   ```bash
   ollama pull <model-name>
   ```

2. Update `.env`:
   ```env
   LLM_MODEL=<model-name>
   ```

3. Or change it in the Streamlit sidebar

## Troubleshooting

### "Connection refused" or "Cannot connect to Ollama"
- Make sure Ollama is running: `ollama serve`
- Check the base URL in `.env` matches your Ollama server
- Default is `http://localhost:11434`

### "Model not found"
- Pull the model first: `ollama pull <model-name>`
- Check available models: `ollama list`
- Verify the model name matches exactly

### Slow responses
- The model is running locally, so speed depends on your hardware
- Try a smaller quantized model (q4_k_s, q4_k_m, etc.)
- Ensure you have enough RAM/VRAM

## Alternative: Using OpenAI

If you want to use OpenAI instead:

1. Update `.env`:
   ```env
   LLM_PROVIDER=openai
   LLM_MODEL=gpt-3.5-turbo
   OPENAI_API_KEY=your_key_here
   ```

2. Or change in Streamlit sidebar

## Model Recommendations

For unrestricted/uncensored models via Ollama:
- `dolphin-mistral` - Good balance of capability and speed
- `dolphin-mixtral` - More capable but slower
- `llama2-uncensored` - Alternative option
- `neural-chat` - Another option

Check available models at: https://ollama.com/library


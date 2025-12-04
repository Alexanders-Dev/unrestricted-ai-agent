# Quick Start Guide

## Installation

1. **Navigate to the project directory:**
   ```bash
   cd unrestricted_ai_agent
   ```

2. **Run the setup script:**
   ```bash
   python setup.py
   ```
   
   Or manually install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure your API key:**
   
   Create a `.env` file in the project root:
   ```env
   OPENAI_API_KEY=your_actual_api_key_here
   ```
   
   Or set it as an environment variable:
   ```bash
   # Windows PowerShell
   $env:OPENAI_API_KEY="your_actual_api_key_here"
   
   # Linux/Mac
   export OPENAI_API_KEY="your_actual_api_key_here"
   ```

## Running the Application

### Option 1: Streamlit Web Interface (Recommended)

```bash
streamlit run app.py
```

The interface will open in your browser at `http://localhost:8501`

### Option 2: Using the Main Entry Point

```bash
python main.py
```

This will automatically launch Streamlit.

### Option 3: CLI Mode (Terminal)

```bash
python main.py --chat
```

## First Steps

1. **Launch the app** using one of the methods above
2. **Enter your API key** in the sidebar (if not set in `.env`)
3. **Choose your mode:**
   - **Ask Question**: For general queries and information
   - **Build Request**: For code generation and tool creation
4. **Start chatting!**

## Example Queries

### Questions
- "What is machine learning?"
- "Explain how neural networks work"
- "Search for the latest developments in AI"

### Build Requests
- "Build a Python script to scrape a website"
- "Create a data analysis tool for CSV files"
- "Generate a web scraper for news articles"

### Self-Modification
- "Improve your responses to be more concise"
- "Modify your code to handle errors better"

## Troubleshooting

### "ModuleNotFoundError"
- Make sure all dependencies are installed: `pip install -r requirements.txt`

### "API key not found"
- Set `OPENAI_API_KEY` in `.env` file or environment variables
- Or enter it in the Streamlit sidebar

### "Streamlit not found"
- Install Streamlit: `pip install streamlit`
- Or run: `pip install -r requirements.txt`

### Code execution errors
- Ensure `enable_code_execution` is enabled in the sidebar
- Check that generated code is valid Python
- Review file permissions

## Configuration

Adjust settings in the Streamlit sidebar:
- **Model**: Choose your LLM model (e.g., gpt-3.5-turbo, gpt-4)
- **Temperature**: Control creativity (0.0 = deterministic, 2.0 = very creative)
- **Restriction Level**: 0 = no restrictions, higher = more restrictions
- **Enable/Disable Features**: Toggle web search, code execution, self-modification

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check out the test suite: `pytest tests/test_agent.py`
- Explore the code in `src/` to understand the architecture
- Customize the agent behavior by modifying `src/agent.py`

Happy coding! 🚀


# Unrestricted AI Agent

An autonomous AI agent built with Python, LangChain, and Streamlit that demonstrates advanced capabilities including dynamic tool creation, code generation, web search, and self-modification.

## ⚠️ Important Notice

This project is a technical demonstration of AI agent capabilities. The agent is designed to be flexible and configurable. Use responsibly and in accordance with applicable laws and regulations.

## Features

- **Flexible Query Processing**: Answer questions and handle various types of requests
- **Dynamic Code Generation**: Generate and execute Python code on-the-fly
- **Web Search Integration**: Real-time information retrieval via DuckDuckGo
- **Self-Modification**: Ability to modify its own behavior based on feedback
- **Streamlit UI**: Modern web-based chat interface
- **CLI Mode**: Terminal-based interaction option
- **Configurable Behavior**: Adjustable restriction levels and capabilities

## Project Structure

```
unrestricted_ai_agent/
├── src/
│   ├── __init__.py
│   ├── agent.py          # Core agent implementation
│   ├── config.py         # Configuration management
│   ├── tools.py          # Custom tools (web search, code gen, etc.)
│   └── self_mod.py       # Self-modification handler
├── interface/
│   └── chat_ui.py        # Streamlit web interface
├── tools/
│   └── generated/        # Auto-generated code files
├── tests/
│   └── test_agent.py     # Test suite
├── main.py               # Main entry point
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## Setup Instructions

### 1. Install Dependencies

```bash
cd unrestricted_ai_agent
pip install -r requirements.txt
```

### 2. Configure API Key

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_api_key_here
```

Or set it as an environment variable:

```bash
export OPENAI_API_KEY=your_api_key_here
```

### 3. Run the Application

#### Option A: Streamlit Web Interface (Recommended)

```bash
streamlit run interface/chat_ui.py
```

Or use the main entry point:

```bash
python main.py
```

#### Option B: CLI Mode

```bash
python main.py --chat
```

## Usage

### Web Interface

1. Launch the Streamlit app
2. Enter your API key in the sidebar (if not set in `.env`)
3. Configure agent settings (model, temperature, etc.)
4. Choose mode: "Ask Question" or "Build Request"
5. Start chatting!

### CLI Mode

```bash
python main.py --chat
```

Commands:
- Type your query and press Enter
- Type `exit` or `quit` to exit
- Type `clear` to clear conversation history

### Example Queries

**Questions:**
- "What is machine learning?"
- "Explain quantum computing"
- "Search for latest AI news"

**Build Requests:**
- "Build a script to scrape a website"
- "Create a data analysis tool for CSV files"
- "Generate a web scraper"

**Self-Modification:**
- "Improve your response style to be more concise"
- "Modify your code to handle errors better"

## Configuration

The agent can be configured via:

1. **Environment Variables**: Set in `.env` file
2. **Streamlit Sidebar**: Adjust settings in real-time
3. **Code**: Modify `src/config.py` for default values

### Key Settings

- `restriction_level`: 0 = no restrictions, higher = more restrictions
- `llm_model`: Model to use (e.g., "gpt-3.5-turbo", "gpt-4")
- `temperature`: Creativity level (0.0 - 2.0)
- `enable_web_search`: Toggle web search capability
- `enable_code_execution`: Toggle code execution
- `enable_self_modification`: Toggle self-modification

## Testing

Run the test suite:

```bash
pytest tests/test_agent.py -v
```

With coverage:

```bash
pytest tests/test_agent.py --cov=src --cov-report=html
```

## Architecture

### Core Components

1. **UnrestrictedAgent**: Main agent class using LangChain's AgentExecutor
2. **Tools**: Custom tools for web search, code generation, file I/O
3. **SelfModificationHandler**: Handles self-modification requests
4. **Configuration**: Pydantic-based configuration management

### Tool System

The agent uses LangChain's tool system with custom tools:

- `web_search`: Search the web for information
- `generate_code`: Create and save code files
- `execute_code`: Execute Python scripts
- `read_file` / `write_file`: File operations

## Limitations & Considerations

1. **API Requirements**: Requires valid OpenAI API key (or compatible endpoint)
2. **Code Execution**: Generated code runs in the same environment - use with caution
3. **Self-Modification**: Changes may require restart to take full effect
4. **Rate Limits**: Subject to API provider rate limits
5. **Cost**: API usage incurs costs based on provider pricing

## Troubleshooting

### "No API key found"
- Set `OPENAI_API_KEY` in `.env` or environment variables
- Or enter it in the Streamlit sidebar

### "Module not found"
- Ensure all dependencies are installed: `pip install -r requirements.txt`

### "Code execution failed"
- Check that `enable_code_execution` is enabled
- Verify generated code is valid Python
- Check file permissions

### Streamlit not launching
- Try: `python -m streamlit run interface/chat_ui.py`
- Check that Streamlit is installed: `pip install streamlit`

## Development

### Adding New Tools

1. Create tool function in `src/tools.py`
2. Add to `create_agent_tools()` function
3. Update agent prompt if needed

### Modifying Agent Behavior

1. Edit `src/agent.py` - `_get_system_prompt()` method
2. Or use self-modification feature at runtime
3. Restart agent for full effect

## License

This project is provided as-is for educational and demonstration purposes.

## Contributing

This is a demonstration project. For production use, consider:
- Adding proper error handling
- Implementing sandboxing for code execution
- Adding authentication/authorization
- Comprehensive testing
- Security audits

## Support

For issues or questions, please review the code and documentation. This is a technical demonstration project.

---

**Built with**: Python, LangChain, Streamlit, DuckDuckGo Search, OpenAI API


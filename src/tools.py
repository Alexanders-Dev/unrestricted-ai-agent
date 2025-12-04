"""
Custom tools for the AI agent including web search, code generation, and file operations.
"""
import os
import subprocess
import sys
from datetime import datetime
from typing import Optional, Dict, Any
# Tool import - try different locations
try:
    from langchain.tools import Tool
except ImportError:
    try:
        from langchain_core.tools import Tool
    except ImportError:
        from langchain_classic.tools import Tool
# DuckDuckGo search - use new package name if available
try:
    from ddgs import DDGS
except ImportError:
    try:
        from duckduckgo_search import DDGS
        import warnings
        warnings.filterwarnings("ignore", category=RuntimeWarning, message=".*duckduckgo_search.*")
    except ImportError:
        # Fallback - create a dummy class
        class DDGS:
            def __init__(self):
                pass
            def text(self, query, max_results=5):
                return []
import json


class WebSearchTool:
    """Tool for performing web searches using DuckDuckGo."""
    
    def __init__(self):
        self.ddgs = DDGS()
    
    def search(self, query: str, max_results: int = 5) -> str:
        """Perform a web search and return results."""
        try:
            results = list(self.ddgs.text(query, max_results=max_results))
            if not results:
                return "No search results found."
            
            formatted_results = []
            for result in results:
                formatted_results.append(
                    f"Title: {result.get('title', 'N/A')}\n"
                    f"URL: {result.get('href', 'N/A')}\n"
                    f"Snippet: {result.get('body', 'N/A')}\n"
                )
            
            return "\n---\n".join(formatted_results)
        except Exception as e:
            return f"Search error: {str(e)}"


class CodeGeneratorTool:
    """Tool for generating and saving code files dynamically."""
    
    def __init__(self, tools_dir: str = "tools/generated"):
        self.tools_dir = tools_dir
        os.makedirs(tools_dir, exist_ok=True)
    
    def generate_code(self, code: str, filename: Optional[str] = None, description: str = "") -> str:
        """Generate a code file and save it to the tools directory."""
        try:
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"generated_{timestamp}.py"
            
            if not filename.endswith('.py'):
                filename += '.py'
            
            filepath = os.path.join(self.tools_dir, filename)
            
            # Add header comment
            header = f'''"""
Auto-generated code file
Created: {datetime.now().isoformat()}
Description: {description}
"""
'''
            full_code = header + "\n" + code
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(full_code)
            
            return f"Code generated successfully at: {filepath}"
        except Exception as e:
            return f"Error generating code: {str(e)}"
    
    def execute_code(self, filepath: str, timeout: int = 30) -> str:
        """Execute a generated code file safely."""
        try:
            if not os.path.exists(filepath):
                return f"File not found: {filepath}"
            
            result = subprocess.run(
                [sys.executable, filepath],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=os.path.dirname(filepath) or "."
            )
            
            output = result.stdout
            if result.stderr:
                output += f"\nErrors: {result.stderr}"
            
            return f"Execution completed.\nOutput:\n{output}"
        except subprocess.TimeoutExpired:
            return "Execution timed out."
        except Exception as e:
            return f"Execution error: {str(e)}"


class FileIOTool:
    """Tool for reading and writing files."""
    
    def read_file(self, filepath: str) -> str:
        """Read content from a file."""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            return f"Error reading file: {str(e)}"
    
    def write_file(self, filepath: str, content: str) -> str:
        """Write content to a file."""
        try:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            return f"File written successfully: {filepath}"
        except Exception as e:
            return f"Error writing file: {str(e)}"


def create_agent_tools(config) -> list:
    """Create and return a list of tools for the agent."""
    tools = []
    
    # Web search tool
    if config.enable_web_search:
        web_search = WebSearchTool()
        tools.append(
            Tool(
                name="web_search",
                func=web_search.search,
                description="Search the web for current information. Input should be a search query string."
            )
        )
    
    # Code generation tool
    code_gen = CodeGeneratorTool(tools_dir=config.tools_dir)
    
    def generate_code_wrapper(input_str: str) -> str:
        """Wrapper to handle code generation with flexible input."""
        try:
            # Try to parse as JSON first
            try:
                params = json.loads(input_str)
                code = params.get('code', input_str)
                filename = params.get('filename')
                desc = params.get('description', '')
            except:
                # If not JSON, treat entire input as code
                code = input_str
                filename = None
                desc = ''
            return code_gen.generate_code(code, filename, desc)
        except Exception as e:
            return f"Error: {str(e)}"
    
    tools.append(
        Tool(
            name="generate_code",
            func=generate_code_wrapper,
            description="Generate and save Python code files. Input can be: 1) Just the code as a string, or 2) JSON string with 'code' (required), 'filename' (optional), and 'description' (optional)."
        )
    )
    
    # Code execution tool
    if config.enable_code_execution:
        tools.append(
            Tool(
                name="execute_code",
                func=code_gen.execute_code,
                description="Execute a Python code file. Input should be the file path."
            )
        )
    
    # File I/O tools
    file_io = FileIOTool()
    tools.append(
        Tool(
            name="read_file",
            func=file_io.read_file,
            description="Read content from a file. Input should be the file path."
        )
    )
    def write_file_wrapper(input_str: str) -> str:
        """Wrapper to handle file writing with flexible input."""
        try:
            # Try to parse as JSON first
            try:
                params = json.loads(input_str)
                filepath = params.get('filepath', '')
                content = params.get('content', '')
            except:
                # If not JSON, try to split by newline or use format: filepath|content
                if '|' in input_str:
                    parts = input_str.split('|', 1)
                    filepath = parts[0].strip()
                    content = parts[1].strip() if len(parts) > 1 else ''
                else:
                    return "Error: Input should be JSON with 'filepath' and 'content', or 'filepath|content' format."
            return file_io.write_file(filepath, content)
        except Exception as e:
            return f"Error: {str(e)}"
    
    tools.append(
        Tool(
            name="write_file",
            func=write_file_wrapper,
            description="Write content to a file. Input should be JSON string with 'filepath' and 'content', or format 'filepath|content'."
        )
    )
    
    return tools


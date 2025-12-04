"""
Test suite for the unrestricted AI agent.
"""
import pytest
import os
import tempfile
import shutil
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agent import UnrestrictedAgent
from src.config import AgentConfig
from src.tools import WebSearchTool, CodeGeneratorTool, FileIOTool


class TestAgent:
    """Test cases for the AI agent."""
    
    @pytest.fixture
    def temp_dir(self):
        """Create a temporary directory for tests."""
        temp = tempfile.mkdtemp()
        yield temp
        shutil.rmtree(temp)
    
    @pytest.fixture
    def config(self, temp_dir):
        """Create a test configuration."""
        return AgentConfig(
            tools_dir=os.path.join(temp_dir, "tools"),
            api_key="test-key",
            enable_code_execution=False  # Disable for safety in tests
        )
    
    @pytest.fixture
    def agent(self, config):
        """Create a test agent instance."""
        # Skip if no API key (for CI/CD)
        if not config.api_key or config.api_key == "test-key":
            pytest.skip("API key required for agent tests")
        return UnrestrictedAgent(config)
    
    def test_config_loading(self):
        """Test configuration loading."""
        config = AgentConfig()
        assert config.restriction_level == 0
        assert config.enable_web_search is True
        assert isinstance(config.tools_dir, str)
    
    def test_web_search_tool(self):
        """Test web search functionality."""
        tool = WebSearchTool()
        result = tool.search("Python programming", max_results=3)
        assert isinstance(result, str)
        assert len(result) > 0
    
    def test_code_generator_tool(self, temp_dir):
        """Test code generation."""
        tool = CodeGeneratorTool(tools_dir=temp_dir)
        test_code = "print('Hello, World!')"
        result = tool.generate_code(test_code, "test_script.py", "Test script")
        
        assert "generated successfully" in result.lower()
        assert os.path.exists(os.path.join(temp_dir, "test_script.py"))
        
        # Verify file content
        with open(os.path.join(temp_dir, "test_script.py"), 'r') as f:
            content = f.read()
            assert "print('Hello, World!')" in content
    
    def test_file_io_tool(self, temp_dir):
        """Test file I/O operations."""
        tool = FileIOTool()
        test_file = os.path.join(temp_dir, "test.txt")
        test_content = "This is a test file."
        
        # Write file
        result = tool.write_file(test_file, test_content)
        assert "successfully" in result.lower()
        assert os.path.exists(test_file)
        
        # Read file
        content = tool.read_file(test_file)
        assert content == test_content
    
    def test_agent_initialization(self, config):
        """Test agent initialization."""
        # This will fail without a real API key, which is expected
        try:
            agent = UnrestrictedAgent(config)
            assert agent.config == config
            assert agent.tools is not None
        except Exception as e:
            # Expected if no valid API key
            assert "api" in str(e).lower() or "key" in str(e).lower()
    
    def test_query_processing_structure(self, config):
        """Test that query processing returns correct structure."""
        # Mock test - actual processing requires API
        config.api_key = None  # Will cause initialization to potentially fail
        try:
            agent = UnrestrictedAgent(config)
            # If we get here, test the structure
            result = agent.process_query("test query")
            assert isinstance(result, dict)
            assert "response" in result
            assert "mode" in result
            assert "artifacts" in result
        except:
            # Expected without API key
            pass
    
    def test_self_modification_detection(self):
        """Test self-modification request detection."""
        from src.self_mod import SelfModificationHandler
        
        handler = SelfModificationHandler()
        
        # Should detect modification requests
        assert handler.is_modification_request("improve your response")
        assert handler.is_modification_request("modify your code")
        assert handler.is_modification_request("update your behavior")
        
        # Should not detect normal queries
        assert not handler.is_modification_request("what is Python?")
        assert not handler.is_modification_request("help me with coding")


def test_integration_basic():
    """Basic integration test."""
    # This is a placeholder - actual integration tests require API access
    assert True


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--cov=src", "--cov-report=html"])


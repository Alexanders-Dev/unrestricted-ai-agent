"""
Configuration module for the unrestricted AI agent.
Uses Pydantic for type-safe configuration management.
"""
from pydantic import BaseModel, Field
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()


class AgentConfig(BaseModel):
    """Configuration model for the AI agent."""
    
    # LLM Configuration
    llm_provider: str = Field(default="ollama", description="LLM provider (ollama, openai, huggingface)")
    llm_model: str = Field(default="neonshark/dolphin-2.8-mistral-7b-v02-q4_k_s", description="Model name to use")
    api_key: Optional[str] = Field(default=None, description="API key for LLM provider (not needed for Ollama)")
    base_url: Optional[str] = Field(default="http://localhost:11434", description="Base URL for local models (Ollama default)")
    
    # Agent Behavior
    restriction_level: int = Field(default=0, description="Restriction level (0 = none, higher = more restrictions)")
    max_iterations: int = Field(default=50, description="Maximum agent iterations")
    temperature: float = Field(default=0.7, description="LLM temperature")
    
    # Tool Configuration
    enable_web_search: bool = Field(default=True, description="Enable web search capability")
    enable_code_execution: bool = Field(default=True, description="Enable code execution")
    enable_self_modification: bool = Field(default=True, description="Enable self-modification")
    
    # File Paths
    tools_dir: str = Field(default="tools/generated", description="Directory for generated tools")
    logs_dir: str = Field(default="logs", description="Directory for logs")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
    
    def __init__(self, **data):
        super().__init__(**data)
        
        # Load from environment variables if not provided
        if "llm_provider" not in data:
            self.llm_provider = os.getenv("LLM_PROVIDER", self.llm_provider)
        
        if "llm_model" not in data:
            self.llm_model = os.getenv("LLM_MODEL", self.llm_model)
        
        if "base_url" not in data:
            self.base_url = os.getenv("BASE_URL", self.base_url)
        
        if "temperature" not in data:
            temp_str = os.getenv("TEMPERATURE")
            if temp_str:
                try:
                    self.temperature = float(temp_str)
                except ValueError:
                    pass
        
        # Load API key from environment if not provided
        if not self.api_key:
            self.api_key = os.getenv("OPENAI_API_KEY") or os.getenv("API_KEY")
        
        # Ensure directories exist
        os.makedirs(self.tools_dir, exist_ok=True)
        os.makedirs(self.logs_dir, exist_ok=True)


def load_config() -> AgentConfig:
    """Load configuration from environment and return AgentConfig instance."""
    return AgentConfig()


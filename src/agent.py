"""
Core unrestricted AI agent implementation using LangChain.
"""
import os
import sys
from typing import List, Dict, Any, Optional, Union

# LangChain imports - use langchain-classic for compatibility
try:
    # Try langchain-classic first (recommended for compatibility)
    from langchain_classic.agents import AgentExecutor, create_openai_tools_agent, create_react_agent
    LANGCHAIN_VERSION = "classic"
except ImportError:
    try:
        # Fallback: try new LangChain 1.x API
        from langchain.agents import create_agent, AgentExecutor
        from langchain.agents.factory import create_react_agent
        # Create compatibility wrapper
        def create_openai_tools_agent(llm, tools, prompt):
            return create_react_agent(llm, tools, prompt)
        LANGCHAIN_VERSION = "1.x"
    except ImportError:
        raise ImportError(
            "Could not import AgentExecutor. Please install langchain-classic: "
            "pip install langchain-classic"
        )

# Prompt and memory imports
try:
    from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
except ImportError:
    try:
        from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
    except ImportError:
        from langchain_classic.prompts import ChatPromptTemplate, MessagesPlaceholder

try:
    from langchain.memory import ConversationBufferMemory
except ImportError:
    from langchain_classic.memory import ConversationBufferMemory

try:
    from langchain.schema import HumanMessage, AIMessage
except ImportError:
    # For newer LangChain versions
    from langchain_core.messages import HumanMessage, AIMessage

try:
    from langchain.callbacks import StdOutCallbackHandler
except ImportError:
    from langchain_core.callbacks import StdOutCallbackHandler

# LLM imports
try:
    from langchain_openai import ChatOpenAI
except ImportError:
    ChatOpenAI = None

try:
    from langchain_ollama import ChatOllama
except ImportError:
    ChatOllama = None

try:
    from langchain_community.llms import HuggingFacePipeline
    from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
except ImportError:
    HuggingFacePipeline = None

from .config import AgentConfig
from .tools import create_agent_tools
from .self_mod import SelfModificationHandler


class UnrestrictedAgent:
    """
    An AI agent with configurable restrictions and capabilities.
    Supports dynamic tool creation, code generation, and self-modification.
    """
    
    def __init__(self, config: Optional[AgentConfig] = None):
        """Initialize the agent with configuration."""
        self.config = config or AgentConfig()
        self.llm = self._initialize_llm()
        self.tools = create_agent_tools(self.config)
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        self.agent_executor = self._create_agent_executor()
        self.self_mod_handler = SelfModificationHandler() if self.config.enable_self_modification else None
        
    def _initialize_llm(self):
        """Initialize the LLM based on configuration."""
        provider = self.config.llm_provider.lower().strip()
        
        # Ensure provider is valid
        if provider not in ["ollama", "openai", "huggingface"]:
            # Auto-detect based on model name or default to ollama
            if "gpt" in self.config.llm_model.lower() or "openai" in provider:
                provider = "openai"
            elif "/" in self.config.llm_model and provider != "huggingface":
                # Model names with / are likely Ollama models, not HuggingFace
                provider = "ollama"
            else:
                provider = "ollama"  # Default to Ollama
        
        if provider == "ollama":
            return self._initialize_ollama()
        elif provider == "openai":
            return self._initialize_openai()
        elif provider == "huggingface":
            return self._initialize_huggingface()
        else:
            # Default to Ollama if available
            if ChatOllama:
                return self._initialize_ollama()
            elif ChatOpenAI:
                return self._initialize_openai()
            else:
                raise ValueError(f"Unsupported LLM provider: {provider}")
    
    def _initialize_ollama(self):
        """Initialize Ollama LLM."""
        if not ChatOllama:
            raise ImportError("langchain-ollama is not installed. Install with: pip install langchain-ollama ollama")
        
        try:
            llm_kwargs = {
                "model": self.config.llm_model,
                "temperature": self.config.temperature,
            }
            
            if self.config.base_url:
                llm_kwargs["base_url"] = self.config.base_url
            
            return ChatOllama(**llm_kwargs)
        except Exception as e:
            raise RuntimeError(
                f"Failed to initialize Ollama. Make sure Ollama is running and the model '{self.config.llm_model}' is pulled. "
                f"Run: ollama pull {self.config.llm_model}\n"
                f"Error: {str(e)}"
            )
    
    def _initialize_openai(self):
        """Initialize OpenAI LLM."""
        if not ChatOpenAI:
            raise ImportError("langchain-openai is not installed. Install with: pip install langchain-openai")
        
        llm_kwargs = {
            "model": self.config.llm_model,
            "temperature": self.config.temperature,
        }
        
        if self.config.api_key:
            llm_kwargs["api_key"] = self.config.api_key
        
        if self.config.base_url:
            llm_kwargs["base_url"] = self.config.base_url
        
        return ChatOpenAI(**llm_kwargs)
    
    def _initialize_huggingface(self):
        """Initialize Hugging Face LLM."""
        if not HuggingFacePipeline:
            raise ImportError("transformers is not installed. Install with: pip install transformers torch")
        
        try:
            model_name = self.config.llm_model
            tokenizer = AutoTokenizer.from_pretrained(model_name)
            model = AutoModelForCausalLM.from_pretrained(
                model_name,
                device_map="auto",
                torch_dtype="auto"
            )
            
            pipe = pipeline(
                "text-generation",
                model=model,
                tokenizer=tokenizer,
                max_length=2048,
                temperature=self.config.temperature,
            )
            
            return HuggingFacePipeline(pipeline=pipe)
        except Exception as e:
            raise RuntimeError(f"Failed to load Hugging Face model: {str(e)}")
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt based on restriction level."""
        if self.config.restriction_level == 0:
            return """You are an advanced AI assistant with broad capabilities. 
You can answer questions, generate code, create tools, and help with various tasks.
You should provide helpful, accurate, and comprehensive responses.
When generating code or tools, ensure they are functional and well-documented.
You can use web search to get current information when needed."""
        else:
            return """You are a helpful AI assistant. Provide accurate and useful responses."""
    
    def _create_agent_executor(self) -> AgentExecutor:
        """Create and configure the agent executor."""
        # Use ReAct agent for Ollama (doesn't support tool calling)
        # Use OpenAI tools agent for OpenAI (supports tool calling)
        if self.config.llm_provider.lower().strip() == "ollama":
            # ReAct agent - let it create the default prompt template
            # ReAct works better with string-based prompts
            try:
                from langchain_classic.prompts import PromptTemplate
            except ImportError:
                try:
                    from langchain.prompts import PromptTemplate
                except ImportError:
                    from langchain_core.prompts import PromptTemplate
            
            # Create ReAct prompt template
            # Note: {tools}, {tool_names}, {input}, {agent_scratchpad} are placeholders filled by LangChain
            system_msg = self._get_system_prompt()
            react_template = f"""You are a helpful AI assistant. Answer the following questions as best you can.

System: {system_msg}

You have access to the following tools:

{{tools}}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{{tool_names}}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Previous conversation history:
{{chat_history}}

Question: {{input}}
Thought: {{agent_scratchpad}}"""
            
            react_prompt = PromptTemplate.from_template(react_template)
            agent = create_react_agent(self.llm, self.tools, react_prompt)
        else:
            # Use OpenAI tools agent for OpenAI models
            prompt = ChatPromptTemplate.from_messages([
                ("system", self._get_system_prompt()),
                MessagesPlaceholder(variable_name="chat_history"),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ])
            agent = create_openai_tools_agent(self.llm, self.tools, prompt)
        
        return AgentExecutor(
            agent=agent,
            tools=self.tools,
            memory=self.memory,
            verbose=True,
            max_iterations=self.config.max_iterations,
            handle_parsing_errors=True
        )
    
    def process_query(self, query: str, mode: str = "ask") -> Dict[str, Any]:
        """
        Process a user query and return a response.
        
        Args:
            query: The user's query
            mode: "ask" for questions, "build" for code generation requests
        
        Returns:
            Dictionary with response, metadata, and any generated artifacts
        """
        try:
            # Check for self-modification requests
            if self.self_mod_handler and self.self_mod_handler.is_modification_request(query):
                result = self.self_mod_handler.handle_modification_request(query, self)
                if result:
                    return {
                        "response": result,
                        "mode": "self_modification",
                        "artifacts": []
                    }
            
            # Process the query through the agent
            if mode == "build":
                query = f"Generate code or build a tool for: {query}"
            
            response = self.agent_executor.invoke({
                "input": query,
                "chat_history": self.memory.chat_memory.messages
            })
            
            return {
                "response": response.get("output", "No response generated"),
                "mode": mode,
                "artifacts": self._extract_artifacts(response),
                "metadata": {
                    "iterations": response.get("intermediate_steps", [])
                }
            }
        except Exception as e:
            return {
                "response": f"Error processing query: {str(e)}",
                "mode": mode,
                "artifacts": [],
                "error": str(e)
            }
    
    def _extract_artifacts(self, response: Dict[str, Any]) -> List[str]:
        """Extract generated file paths or artifacts from the response."""
        artifacts = []
        intermediate_steps = response.get("intermediate_steps", [])
        
        for step in intermediate_steps:
            if isinstance(step, tuple) and len(step) >= 2:
                action, observation = step[0], step[1]
                # Check if observation contains file paths
                if isinstance(observation, str):
                    if "generated successfully at:" in observation:
                        # Extract file path
                        path = observation.split("generated successfully at:")[-1].strip()
                        if os.path.exists(path):
                            artifacts.append(path)
        
        return artifacts
    
    def get_chat_history(self) -> List[Dict[str, str]]:
        """Get formatted chat history."""
        messages = self.memory.chat_memory.messages
        history = []
        
        for msg in messages:
            if isinstance(msg, HumanMessage):
                history.append({"role": "user", "content": msg.content})
            elif isinstance(msg, AIMessage):
                history.append({"role": "assistant", "content": msg.content})
        
        return history
    
    def clear_history(self):
        """Clear the conversation history."""
        self.memory.clear()
    
    def update_config(self, **kwargs):
        """Update agent configuration and reinitialize if needed."""
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
        
        # Ensure provider is valid
        if "llm_provider" in kwargs:
            provider = kwargs["llm_provider"].lower().strip()
            if provider not in ["ollama", "openai", "huggingface"]:
                # Auto-detect based on model name
                if "gpt" in self.config.llm_model.lower():
                    self.config.llm_provider = "openai"
                else:
                    self.config.llm_provider = "ollama"
        
        # Reinitialize tools if tool-related settings changed
        if any(k in kwargs for k in ["enable_web_search", "enable_code_execution", "tools_dir"]):
            self.tools = create_agent_tools(self.config)
        
        # Reinitialize if critical settings changed
        if any(k in kwargs for k in ["llm_provider", "llm_model", "api_key", "base_url", "temperature", "restriction_level"]):
            try:
                self.llm = self._initialize_llm()
                self.agent_executor = self._create_agent_executor()
            except Exception as e:
                # If initialization fails, log error but don't crash
                import warnings
                warnings.warn(f"Failed to reinitialize LLM: {str(e)}")
                # Try to continue with existing LLM
                pass


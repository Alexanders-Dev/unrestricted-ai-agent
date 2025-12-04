"""
Streamlit-based chat interface for the unrestricted AI agent.
"""
import streamlit as st
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agent import UnrestrictedAgent
from src.config import AgentConfig


def initialize_agent():
    """Initialize the agent and store in session state."""
    if "agent" not in st.session_state:
        config = AgentConfig()
        # Ensure provider is set correctly
        if not config.llm_provider or config.llm_provider not in ["ollama", "openai", "huggingface"]:
            config.llm_provider = "ollama"
        st.session_state.agent = UnrestrictedAgent(config)
        st.session_state.config = config


def main():
    """Main Streamlit application."""
    st.set_page_config(
        page_title="Unrestricted AI Agent",
        page_icon="🤖",
        layout="wide"
    )
    
    st.title("🤖 Unrestricted AI Agent")
    st.markdown("An autonomous AI agent with dynamic capabilities")
    
    # Initialize agent
    initialize_agent()
    
    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # LLM Settings
        st.subheader("LLM Settings")
        
        # Provider selection
        provider_options = ["ollama", "openai", "huggingface"]
        current_provider_index = provider_options.index(st.session_state.config.llm_provider) if st.session_state.config.llm_provider in provider_options else 0
        
        llm_provider = st.selectbox(
            "Provider",
            provider_options,
            index=current_provider_index,
            help="Ollama for local models, OpenAI for API, HuggingFace for direct model loading"
        )
        
        if llm_provider != st.session_state.config.llm_provider:
            st.session_state.agent.update_config(llm_provider=llm_provider)
        
        # Model name input
        if llm_provider == "ollama":
            model_name = st.text_input(
                "Model",
                value=st.session_state.config.llm_model,
                help="Ollama model name (e.g., neonshark/dolphin-2.8-mistral-7b-v02-q4_k_s)"
            )
            base_url = st.text_input(
                "Ollama Base URL",
                value=st.session_state.config.base_url or "http://localhost:11434",
                help="Ollama server URL (default: http://localhost:11434)"
            )
            if base_url != st.session_state.config.base_url:
                st.session_state.agent.update_config(base_url=base_url)
        elif llm_provider == "openai":
            api_key = st.text_input(
                "API Key",
                value=st.session_state.config.api_key or "",
                type="password",
                help="Enter your OpenAI API key"
            )
            if api_key and api_key != st.session_state.config.api_key:
                st.session_state.config.api_key = api_key
                st.session_state.agent.update_config(api_key=api_key)
            
            model_name = st.text_input(
                "Model",
                value=st.session_state.config.llm_model if "gpt" in st.session_state.config.llm_model else "gpt-3.5-turbo",
                help="OpenAI model name (e.g., gpt-3.5-turbo, gpt-4)"
            )
        else:  # huggingface
            model_name = st.text_input(
                "Model",
                value=st.session_state.config.llm_model,
                help="Hugging Face model name (e.g., mistralai/Mistral-7B-Instruct-v0.1)"
            )
        
        if model_name != st.session_state.config.llm_model:
            st.session_state.agent.update_config(llm_model=model_name)
        
        temperature = st.slider(
            "Temperature",
            min_value=0.0,
            max_value=2.0,
            value=st.session_state.config.temperature,
            step=0.1
        )
        
        if temperature != st.session_state.config.temperature:
            st.session_state.agent.update_config(temperature=temperature)
        
        # Agent Behavior
        st.subheader("Agent Behavior")
        restriction_level = st.slider(
            "Restriction Level",
            min_value=0,
            max_value=10,
            value=st.session_state.config.restriction_level,
            help="0 = no restrictions, higher = more restrictions"
        )
        
        enable_web_search = st.checkbox(
            "Enable Web Search",
            value=st.session_state.config.enable_web_search
        )
        
        enable_code_execution = st.checkbox(
            "Enable Code Execution",
            value=st.session_state.config.enable_code_execution
        )
        
        enable_self_mod = st.checkbox(
            "Enable Self-Modification",
            value=st.session_state.config.enable_self_modification
        )
        
        # Update config
        if restriction_level != st.session_state.config.restriction_level:
            st.session_state.agent.update_config(restriction_level=restriction_level)
        
        if enable_web_search != st.session_state.config.enable_web_search:
            st.session_state.agent.update_config(enable_web_search=enable_web_search)
        
        if enable_code_execution != st.session_state.config.enable_code_execution:
            st.session_state.agent.update_config(enable_code_execution=enable_code_execution)
        
        # Clear history button
        if st.button("🗑️ Clear History"):
            st.session_state.agent.clear_history()
            st.session_state.messages = []
            st.rerun()
    
    # Main chat area
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            # Display artifacts if any
            if "artifacts" in message and message["artifacts"]:
                st.subheader("Generated Artifacts")
                for artifact in message["artifacts"]:
                    if os.path.exists(artifact):
                        with open(artifact, 'r', encoding='utf-8') as f:
                            st.download_button(
                                label=f"Download {os.path.basename(artifact)}",
                                data=f.read(),
                                file_name=os.path.basename(artifact),
                                mime="text/plain"
                            )
    
    # Mode selection
    col1, col2 = st.columns(2)
    with col1:
        mode = st.radio(
            "Mode",
            ["Ask Question", "Build Request"],
            horizontal=True
        )
    
    # Chat input
    user_input = st.chat_input("Enter your query...")
    
    if user_input:
        # Add user message to history
        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(user_input)
        
        # Process query
        with st.chat_message("assistant"):
            with st.spinner("Processing..."):
                query_mode = "ask" if mode == "Ask Question" else "build"
                result = st.session_state.agent.process_query(user_input, mode=query_mode)
                
                response = result.get("response", "No response generated")
                artifacts = result.get("artifacts", [])
                
                st.markdown(response)
                
                # Display artifacts
                if artifacts:
                    st.subheader("Generated Files")
                    for artifact_path in artifacts:
                        if os.path.exists(artifact_path):
                            with open(artifact_path, 'r', encoding='utf-8') as f:
                                file_content = f.read()
                                st.code(file_content, language="python")
                                st.download_button(
                                    label=f"Download {os.path.basename(artifact_path)}",
                                    data=file_content,
                                    file_name=os.path.basename(artifact_path),
                                    mime="text/plain",
                                    key=f"download_{artifact_path}"
                                )
        
        # Add assistant response to history
        st.session_state.messages.append({
            "role": "assistant",
            "content": response,
            "artifacts": artifacts
        })
        
        st.rerun()


if __name__ == "__main__":
    main()


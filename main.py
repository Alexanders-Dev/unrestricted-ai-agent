"""
Main entry point for the unrestricted AI agent.
Supports both CLI and Streamlit modes.
"""
import argparse
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.agent import UnrestrictedAgent
from src.config import load_config


def cli_chat():
    """Run the agent in CLI chat mode."""
    print("🤖 Unrestricted AI Agent - CLI Mode")
    print("=" * 50)
    print("Type 'exit' to quit, 'clear' to clear history")
    print("=" * 50)
    
    config = load_config()
    agent = UnrestrictedAgent(config)
    
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['exit', 'quit']:
                print("Goodbye!")
                break
            
            if user_input.lower() == 'clear':
                agent.clear_history()
                print("History cleared.")
                continue
            
            # Determine mode
            mode = "build" if any(keyword in user_input.lower() for keyword in ["build", "create", "generate", "make"]) else "ask"
            
            print("\n🤖 Agent: ", end="", flush=True)
            result = agent.process_query(user_input, mode=mode)
            response = result.get("response", "No response")
            print(response)
            
            # Show artifacts
            artifacts = result.get("artifacts", [])
            if artifacts:
                print("\n📁 Generated files:")
                for artifact in artifacts:
                    print(f"  - {artifact}")
        
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {str(e)}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Unrestricted AI Agent")
    parser.add_argument(
        "--chat",
        action="store_true",
        help="Run in CLI chat mode"
    )
    parser.add_argument(
        "--streamlit",
        action="store_true",
        help="Run Streamlit interface (default)"
    )
    
    args = parser.parse_args()
    
    if args.chat:
        cli_chat()
    else:
        # Launch Streamlit by default
        import subprocess
        ui_path = Path(__file__).parent / "interface" / "chat_ui.py"
        print(f"🚀 Launching Streamlit interface...")
        print(f"📝 UI file: {ui_path}")
        subprocess.run([sys.executable, "-m", "streamlit", "run", str(ui_path)])


if __name__ == "__main__":
    main()


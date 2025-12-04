"""
Streamlit app entry point for easy deployment.
This file allows running: streamlit run app.py
"""
import sys
from pathlib import Path

# Add interface to path
sys.path.insert(0, str(Path(__file__).parent))

# Import and run the chat UI
from interface.chat_ui import main

if __name__ == "__main__":
    main()


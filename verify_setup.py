"""
Verification script to check if the project is set up correctly.
"""
import sys
import importlib
from pathlib import Path


def check_import(module_name, package_name=None):
    """Check if a module can be imported."""
    try:
        importlib.import_module(module_name)
        print(f"✓ {package_name or module_name}")
        return True
    except ImportError as e:
        print(f"✗ {package_name or module_name} - {str(e)}")
        return False


def check_file(filepath):
    """Check if a file exists."""
    if Path(filepath).exists():
        print(f"✓ {filepath}")
        return True
    else:
        print(f"✗ {filepath} - File not found")
        return False


def main():
    """Main verification function."""
    print("🔍 Verifying Unrestricted AI Agent Setup")
    print("=" * 50)
    
    # Check Python version
    print(f"\n📌 Python Version: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    
    # Check required files
    print("\n📁 Checking project structure...")
    files_ok = True
    required_files = [
        "src/agent.py",
        "src/config.py",
        "src/tools.py",
        "src/self_mod.py",
        "interface/chat_ui.py",
        "main.py",
        "app.py",
        "requirements.txt",
        "README.md"
    ]
    
    for filepath in required_files:
        if not check_file(filepath):
            files_ok = False
    
    # Check dependencies
    print("\n📦 Checking dependencies...")
    deps_ok = True
    dependencies = [
        ("langchain", "LangChain"),
        ("langchain_openai", "LangChain OpenAI"),
        ("langchain_community", "LangChain Community"),
        ("streamlit", "Streamlit"),
        ("duckduckgo_search", "DuckDuckGo Search"),
        ("openai", "OpenAI"),
        ("pydantic", "Pydantic"),
        ("watchdog", "Watchdog"),
        ("dotenv", "python-dotenv"),
    ]
    
    for module, name in dependencies:
        if not check_import(module, name):
            deps_ok = False
    
    # Check .env file
    print("\n🔐 Checking configuration...")
    env_exists = check_file(".env")
    if not env_exists:
        print("⚠️  .env file not found. Create it and add your OPENAI_API_KEY")
    
    # Summary
    print("\n" + "=" * 50)
    if files_ok and deps_ok:
        if env_exists:
            print("✅ Setup verification complete! Project is ready to use.")
        else:
            print("✅ Setup verification complete!")
            print("⚠️  Remember to create .env file with your API key")
        print("\n🚀 Run: streamlit run app.py")
    else:
        print("❌ Setup incomplete. Please fix the issues above.")
        if not deps_ok:
            print("\n💡 Try: pip install -r requirements.txt")


if __name__ == "__main__":
    main()


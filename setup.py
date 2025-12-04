"""
Setup script for the unrestricted AI agent.
"""
import subprocess
import sys
import os
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required.")
        sys.exit(1)
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} detected")


def install_dependencies():
    """Install required dependencies."""
    print("\n📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("✗ Failed to install dependencies")
        return False


def create_env_file():
    """Create .env file if it doesn't exist."""
    env_file = Path(".env")
    if not env_file.exists():
        print("\n📝 Creating .env file...")
        env_file.write_text("""# OpenAI API Configuration
OPENAI_API_KEY=your_api_key_here

# Optional: Custom API endpoint
# BASE_URL=https://api.openai.com/v1

# Optional: Default model
# LLM_MODEL=gpt-3.5-turbo

# Optional: Temperature (0.0 - 2.0)
# TEMPERATURE=0.7
""")
        print("✓ .env file created. Please add your API key.")
    else:
        print("✓ .env file already exists")


def verify_structure():
    """Verify project structure."""
    print("\n📁 Verifying project structure...")
    required_dirs = ["src", "interface", "tools/generated", "tests"]
    all_exist = True
    
    for dir_path in required_dirs:
        if not Path(dir_path).exists():
            print(f"✗ Missing directory: {dir_path}")
            all_exist = False
        else:
            print(f"✓ {dir_path} exists")
    
    return all_exist


def main():
    """Main setup function."""
    print("🚀 Setting up Unrestricted AI Agent")
    print("=" * 50)
    
    # Change to script directory
    os.chdir(Path(__file__).parent)
    
    check_python_version()
    
    if not verify_structure():
        print("\n⚠️  Some directories are missing. Creating them...")
        for dir_path in ["src", "interface", "tools/generated", "tests", "logs"]:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    if install_dependencies():
        create_env_file()
        print("\n" + "=" * 50)
        print("✅ Setup complete!")
        print("\nNext steps:")
        print("1. Add your OpenAI API key to the .env file")
        print("2. Run: streamlit run app.py")
        print("   Or: python main.py --chat (for CLI mode)")
    else:
        print("\n❌ Setup failed. Please install dependencies manually.")


if __name__ == "__main__":
    main()


#!/usr/bin/env python3
"""
Development setup script for the Workflow Orchestrator Framework.

This script sets up the development environment with all necessary dependencies.
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(cmd, description):
    """Run a command and handle errors."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(f"   Command: {' '.join(cmd)}")
        print(f"   Error: {e.stderr}")
        return False

def setup_development():
    """Set up the development environment."""
    print("🚀 Setting up Workflow Orchestrator Framework Development Environment")
    print("=" * 70)
    
    # Check if we're in a virtual environment
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("⚠️  Warning: Not running in a virtual environment")
        print("   Consider creating one with: python -m venv venv")
        print("   Then activate it and run this script again.")
        print()
    
    # Install development dependencies
    print("📦 Installing development dependencies...")
    
    # Install the package in editable mode
    if not run_command([sys.executable, "-m", "pip", "install", "-e", ".[dev]"], 
                      "Installing package in editable mode"):
        return False
    
    # Install additional development tools
    dev_tools = [
        ("pre-commit", "Installing pre-commit hooks"),
        ("coverage", "Installing coverage tool"),
    ]
    
    for tool, description in dev_tools:
        if not run_command([sys.executable, "-m", "pip", "install", tool], description):
            return False
    
    # Set up pre-commit hooks
    print("🔧 Setting up pre-commit hooks...")
    if not run_command(["pre-commit", "install"], "Installing pre-commit hooks"):
        print("⚠️  Pre-commit installation failed, but continuing...")
    
    # Create necessary directories
    print("📁 Creating necessary directories...")
    directories = [
        "results",
        "output",
        "temp",
        "logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"   ✅ Created {directory}/")
    
    # Create example environment file
    env_file = Path(".env.example")
    if not env_file.exists():
        env_content = """# Workflow Orchestrator Framework Environment Variables

# Supabase Configuration
SUPABASE_URL=your_supabase_url_here
SUPABASE_KEY=your_supabase_key_here

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Database Configuration
DATABASE_URL=your_database_url_here

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=workflow.log

# Development Configuration
DEBUG=True
TESTING=False
"""
        env_file.write_text(env_content)
        print("   ✅ Created .env.example")
    
    print("\n🎉 Development environment setup completed!")
    print("\n📋 Next steps:")
    print("   1. Copy .env.example to .env and fill in your configuration")
    print("   2. Run tests with: python run_tests.py")
    print("   3. Start developing!")
    
    return True

def main():
    """Main setup function."""
    try:
        success = setup_development()
        return 0 if success else 1
    except KeyboardInterrupt:
        print("\n❌ Setup interrupted by user")
        return 1
    except Exception as e:
        print(f"\n💥 Setup failed with error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 
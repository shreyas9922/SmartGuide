#!/usr/bin/env python3
"""
Quick Start Script for Modern Professional Website
This script helps you set up the Flask application with Firebase integration.
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def print_banner():
    """Print the welcome banner"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                    🚀 WEBSITE SETUP WIZARD                   ║
║                                                              ║
║  Modern Professional Website with Python Flask + Firebase   ║
╚══════════════════════════════════════════════════════════════╝
    """)

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required!")
        print(f"   Current version: {sys.version}")
        sys.exit(1)
    print(f"✅ Python {sys.version.split()[0]} detected")

def install_dependencies():
    """Install required Python packages"""
    print("\n📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully!")
    except subprocess.CalledProcessError:
        print("❌ Error installing dependencies. Please run manually:")
        print("   pip install -r requirements.txt")
        return False
    return True

def create_directories():
    """Create necessary directories if they don't exist"""
    directories = ['templates', 'static', 'logs']
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
    print("✅ Directories created")

def setup_firebase_config():
    """Help user set up Firebase configuration"""
    print("\n🔥 Firebase Setup")
    print("=" * 50)
    
    # Check if firebase-key.json exists
    if os.path.exists('firebase-key.json'):
        print("✅ Firebase key file found")
        return True
    
    print("📋 To complete Firebase setup:")
    print("1. Go to https://console.firebase.google.com/")
    print("2. Create a new project or select existing")
    print("3. Enable Firestore Database")
    print("4. Go to Project Settings > Service Accounts")
    print("5. Generate new private key")
    print("6. Download and rename to 'firebase-key.json'")
    print("7. Place it in this project directory")
    
    response = input("\n❓ Do you want to continue without Firebase? (y/n): ").lower()
    if response == 'y':
        print("⚠️  Running without Firebase - some features will be limited")
        return False
    else:
        print("📝 Please set up Firebase and run this script again")
        return False

def create_env_file():
    """Create .env file with basic configuration"""
    env_content = """# Flask Configuration
FLASK_SECRET_KEY=your-super-secret-key-change-this-in-production
FLASK_ENV=development

# Firebase Configuration (optional)
# FIREBASE_PROJECT_ID=your-project-id
# FIREBASE_PRIVATE_KEY_ID=your-private-key-id
# FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\\nYOUR_PRIVATE_KEY\\n-----END PRIVATE KEY-----\\n"
# FIREBASE_CLIENT_EMAIL=firebase-adminsdk-xxxxx@your-project-id.iam.gserviceaccount.com
# FIREBASE_CLIENT_ID=your-client-id
# FIREBASE_CLIENT_X509_CERT_URL=https://www.googleapis.com/robot/v1/metadata/x509/firebase-adminsdk-xxxxx%40your-project-id.iam.gserviceaccount.com
"""
    
    if not os.path.exists('.env'):
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✅ .env file created")
    else:
        print("✅ .env file already exists")

def test_installation():
    """Test if everything is working"""
    print("\n🧪 Testing installation...")
    
    # Test Python imports
    try:
        import flask
        print("✅ Flask imported successfully")
    except ImportError:
        print("❌ Flask import failed")
        return False
    
    try:
        import firebase_admin
        print("✅ Firebase Admin imported successfully")
    except ImportError:
        print("⚠️  Firebase Admin not available (will run in local mode)")
    
    return True

def show_next_steps():
    """Show next steps to the user"""
    print("\n🎉 Setup Complete!")
    print("=" * 50)
    print("\n📋 Next Steps:")
    print("1. 🔥 Set up Firebase (if not done already)")
    print("2. 🚀 Run the application:")
    print("   python app.py")
    print("3. 🌐 Open your browser:")
    print("   Main site: http://localhost:5000")
    print("   Admin panel: http://localhost:5000/admin")
    print("\n📚 Documentation:")
    print("   - Setup Guide: SETUP.md")
    print("   - README: README.md")
    print("\n🔧 Customization:")
    print("   - Edit templates/index.html for content")
    print("   - Modify static/styles.css for styling")
    print("   - Update static/script.js for functionality")

def main():
    """Main setup function"""
    print_banner()
    
    # Check Python version
    check_python_version()
    
    # Create directories
    create_directories()
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Setup failed at dependency installation")
        return
    
    # Test installation
    if not test_installation():
        print("❌ Setup failed at installation test")
        return
    
    # Setup Firebase (optional)
    firebase_ready = setup_firebase_config()
    
    # Create environment file
    create_env_file()
    
    # Show next steps
    show_next_steps()
    
    if firebase_ready:
        print("\n✅ Full setup complete! You're ready to go!")
    else:
        print("\n⚠️  Basic setup complete. Firebase setup pending.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Setup cancelled by user")
    except Exception as e:
        print(f"\n❌ Setup failed with error: {e}")
        print("Please check the error and try again")

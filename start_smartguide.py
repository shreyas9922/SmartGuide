#!/usr/bin/env python3
"""
🚀 SmartGuide Startup Script
Quick and easy way to start your AI-powered event management platform
"""

import os
import sys
import subprocess
import webbrowser
import time

def print_banner():
    """Display the SmartGuide banner"""
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                    🚀 SmartGuide 🚀                        ║
    ║              AI-Powered Event Management                    ║
    ║                                                              ║
    ║         Your supportive planning assistant that cares        ║
    ║              about your feelings! 💝                        ║
    ╚══════════════════════════════════════════════════════════════╝
    """)

def check_python():
    """Check if Python is available"""
    try:
        version = sys.version_info
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
        return True
    except Exception as e:
        print(f"❌ Python not found: {e}")
        return False

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = ['flask', 'flask_cors', 'firebase_admin']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package} is installed")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} is missing")
    
    return missing_packages

def install_dependencies():
    """Install missing dependencies"""
    print("\n🔧 Installing missing dependencies...")
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        print("💡 Try running: pip install flask flask-cors firebase-admin")
        return False

def start_smartguide():
    """Start the SmartGuide Flask application"""
    print("\n🚀 Starting SmartGuide...")
    print("📱 Your website will be available at: http://localhost:5000")
    print("⏳ Opening your browser in 3 seconds...")
    
    # Wait a moment for Flask to start
    time.sleep(3)
    
    # Open the browser
    try:
        webbrowser.open('http://localhost:5000')
        print("✅ Browser opened automatically!")
    except Exception as e:
        print(f"⚠️  Could not open browser automatically: {e}")
        print("💡 Please open http://localhost:5000 manually in your browser")
    
    print("\n🎉 SmartGuide is now running!")
    print("📋 Press Ctrl+C to stop the server")
    print("\n" + "="*60)
    
    # Start the Flask app
    try:
        subprocess.run([sys.executable, 'app.py'])
    except KeyboardInterrupt:
        print("\n\n🛑 SmartGuide stopped by user")
        print("👋 Thanks for using SmartGuide!")

def main():
    """Main startup function"""
    print_banner()
    
    print("💡 Note: For Google Sign-in setup, see GOOGLE_SETUP.md")
    print("🤖 New Features: Enhanced LLM Chat System & User Profiles")
    print("🎯 Multi-Event Planning: AI-powered conflict detection & resolution")
    print("🌐 Multilingual Support: English, Hindi, and Marathi AI assistance")
    print("🔄 Event Replanning: AI-powered suggestions for event improvements")
    print("🤖 Enhanced AI Chat: Human-like, empathetic responses with emotional intelligence")
    print("📊 Fully Functional Demo Events: Comprehensive planning with risk management")
    print("="*60)
    
    # Check Python
    if not check_python():
        print("❌ Please install Python 3.7+ and try again")
        return
    
    # Check dependencies
    missing = check_dependencies()
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        install_choice = input("🔧 Would you like to install missing dependencies? (y/n): ").lower()
        
        if install_choice in ['y', 'yes']:
            if not install_dependencies():
                return
        else:
            print("❌ Cannot start SmartGuide without required dependencies")
            return
    
    # Check if app.py exists
    if not os.path.exists('app.py'):
        print("❌ app.py not found in current directory")
        print("💡 Please run this script from your SmartGuide project folder")
        return
    
    # Start SmartGuide
    start_smartguide()

if __name__ == "__main__":
    main()

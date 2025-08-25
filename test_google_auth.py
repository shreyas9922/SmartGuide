#!/usr/bin/env python3
"""
Test script for Google OAuth integration in SmartGuide
"""

import requests
import json

def test_google_auth_flow():
    """Test the Google OAuth flow endpoints"""
    
    base_url = "http://localhost:5000"
    
    print("🧪 Testing Google OAuth Integration for SmartGuide")
    print("=" * 50)
    
    # Test 1: Check if the app is running
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("✅ Main application is running")
        else:
            print(f"❌ Main application returned status {response.status_code}")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to application. Make sure it's running on http://localhost:5000")
        return
    
    # Test 2: Check login page
    try:
        response = requests.get(f"{base_url}/login")
        if response.status_code == 200:
            print("✅ Login page is accessible")
        else:
            print(f"❌ Login page returned status {response.status_code}")
    except Exception as e:
        print(f"❌ Error accessing login page: {e}")
    
    # Test 3: Check register page
    try:
        response = requests.get(f"{base_url}/register")
        if response.status_code == 200:
            print("✅ Register page is accessible")
        else:
            print(f"❌ Register page returned status {response.status_code}")
    except Exception as e:
        print(f"❌ Error accessing register page: {e}")
    
    # Test 4: Check Google OAuth initiation endpoint
    try:
        response = requests.get(f"{base_url}/auth/google", allow_redirects=False)
        if response.status_code in [302, 301]:  # Redirect expected
            print("✅ Google OAuth initiation endpoint is working")
            print(f"   Redirecting to: {response.headers.get('Location', 'Unknown')}")
        else:
            print(f"❌ Google OAuth initiation returned status {response.status_code}")
    except Exception as e:
        print(f"❌ Error accessing Google OAuth: {e}")
    
    print("\n" + "=" * 50)
    print("📋 Next Steps:")
    print("1. Make sure your Flask app is running: python app.py")
    print("2. Update the OAuth client ID in app.py (see GOOGLE_SETUP.md)")
    print("3. Enable Google Sign-in in Firebase Console")
    print("4. Test the complete OAuth flow manually")
    print("\n🔗 Useful URLs:")
    print(f"   - Main App: {base_url}")
    print(f"   - Login: {base_url}/login")
    print(f"   - Register: {base_url}/register")
    print(f"   - Google Auth: {base_url}/auth/google")

if __name__ == "__main__":
    test_google_auth_flow()

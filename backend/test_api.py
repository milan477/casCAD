#!/usr/bin/env python3
"""
Test script for Claude CAD Copilot API
"""

import requests
import sys
import json
from pathlib import Path
from dotenv import load_dotenv
import os

# Load environment variables
env_path = Path(__file__).parent / ".env"
load_dotenv(env_path)

API_BASE = "http://localhost:8000"
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

def test_health():
    """Test API health endpoint"""
    try:
        response = requests.get(f"{API_BASE}/api/health", timeout=5)
        if response.status_code == 200:
            print("✅ API is healthy")
            print(f"   Response: {response.json()}")
            return True
        else:
            print(f"❌ API health check failed: {response.status_code}")
            return False
    except requests.ConnectionError:
        print("❌ Cannot connect to API. Is the backend running on port 8000?")
        return False
    except Exception as e:
        print(f"❌ Error testing health: {e}")
        return False

def test_design_endpoint():
    """Test design generation endpoint"""
    if not ANTHROPIC_API_KEY:
        print("⚠️  ANTHROPIC_API_KEY not set in .env")
        return False
    
    try:
        payload = {
            "description": "Create a cube 100mm on each side, red color",
            "style": "simple",
            "units": "mm"
        }
        response = requests.post(
            f"{API_BASE}/api/design",
            json=payload,
            timeout=30
        )
        if response.status_code == 200:
            print("✅ Design endpoint working")
            data = response.json()
            print(f"   Generated script has {len(data.get('script', ''))} characters")
            return True
        else:
            print(f"❌ Design endpoint failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except requests.ConnectionError:
        print("❌ Cannot connect to API. Is the backend running?")
        return False
    except Exception as e:
        print(f"❌ Error testing design endpoint: {e}")
        return False

def test_chat_endpoint():
    """Test chat endpoint"""
    if not ANTHROPIC_API_KEY:
        print("⚠️  ANTHROPIC_API_KEY not set in .env")
        return False
    
    try:
        payload = {
            "message": "How do I create a cylinder in FreeCAD?",
            "context": "User is asking about FreeCAD operations"
        }
        response = requests.post(
            f"{API_BASE}/api/chat",
            json=payload,
            timeout=30
        )
        if response.status_code == 200:
            print("✅ Chat endpoint working")
            data = response.json()
            print(f"   Response length: {len(data.get('response', ''))} characters")
            return True
        else:
            print(f"❌ Chat endpoint failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except requests.ConnectionError:
        print("❌ Cannot connect to API. Is the backend running?")
        return False
    except Exception as e:
        print(f"❌ Error testing chat endpoint: {e}")
        return False

def main():
    print("🧪 Claude CAD Copilot - API Test Suite\n")
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--health":
            test_health()
        elif sys.argv[1] == "--design":
            test_design_endpoint()
        elif sys.argv[1] == "--chat":
            test_chat_endpoint()
        elif sys.argv[1] == "--all":
            test_health()
            test_design_endpoint()
            test_chat_endpoint()
        else:
            print(f"Unknown option: {sys.argv[1]}")
            print("Usage: python test_api.py [--health|--design|--chat|--all]")
    else:
        # Run all tests by default
        print("Running all tests...\n")
        results = []
        results.append(("Health Check", test_health()))
        print()
        results.append(("Design Endpoint", test_design_endpoint()))
        print()
        results.append(("Chat Endpoint", test_chat_endpoint()))
        print()
        
        passed = sum(1 for _, result in results if result)
        total = len(results)
        print(f"\n📊 Results: {passed}/{total} tests passed")

if __name__ == "__main__":
    main()

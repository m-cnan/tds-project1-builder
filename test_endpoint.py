#!/usr/bin/env python3
"""
Test script for the TDS Project 1 endpoint.

This script tests both Round 1 and Round 2 scenarios.
"""
import json
import requests
import base64
import time

# Configuration - UPDATE THESE FOR YOUR DEPLOYMENT
BASE_URL = "https://your-username-your-space.hf.space"  # Update with your HF Space URL
TEST_SECRET = "Sinan03"  # Your secret from .env

def test_round_1():
    """Test Round 1 - New repository creation"""
    print("🧪 Testing Round 1...")
    
    # Sample attachment (small CSV)
    csv_content = "name,age,city\nJohn,25,NYC\nJane,30,LA"
    csv_b64 = base64.b64encode(csv_content.encode()).decode()
    
    payload = {
        "email": "test@example.com",
        "secret": TEST_SECRET,
        "task": "test-task-123",
        "round": 1,
        "nonce": f"round1-{int(time.time())}",
        "brief": "Create a simple HTML page that displays a table with the provided CSV data. Make it responsive with a nice header saying 'Data Dashboard'. Add some basic styling.",
        "checks": "",
        "evaluation_url": "https://webhook.site/#!/your-unique-id",  # Get from webhook.site
        "attachments": [
            {
                "filename": "data.csv",
                "content": csv_b64
            }
        ]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/task", json=payload, timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            print("✅ Round 1 test successful!")
            return payload["task"]
        else:
            print("❌ Round 1 test failed!")
            return None
            
    except Exception as e:
        print(f"❌ Error in Round 1 test: {e}")
        return None

def test_round_2(task):
    """Test Round 2 - Update existing repository"""
    print("\n🧪 Testing Round 2...")
    
    payload = {
        "email": "test@example.com",
        "secret": TEST_SECRET,
        "task": task,  # Same task as Round 1
        "round": 2,
        "nonce": f"round2-{int(time.time())}",
        "brief": "Update the existing page with the following modifications",
        "checks": "",
                "evaluation_url": "https://webhook.site/#!/your-unique-id",  # Get from webhook.site
    }
        "round2": [
            {
                "brief": "Add a search box above the table that allows filtering the data by name",
                "checks": "document.querySelector('#search-box') !== null && document.querySelector('#search-box').type === 'text'"
            },
            {
                "brief": "Add a dark mode toggle button in the top right corner",
                "checks": "document.querySelector('#dark-mode-toggle') !== null && document.querySelector('#dark-mode-toggle').tagName === 'BUTTON'"
            }
        ]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/task", json=payload, timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            print("✅ Round 2 test successful!")
        else:
            print("❌ Round 2 test failed!")
            
    except Exception as e:
        print(f"❌ Error in Round 2 test: {e}")

def test_health_check():
    """Test basic health check"""
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"Health check: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting TDS Project 1 endpoint tests...")
    
    # Test health
    if not test_health_check():
        print("❌ Server is not running! Start with: uvicorn app.server:app --reload")
        exit(1)
    
    # Test Round 1
    task = test_round_1()
    
    if task:
        # Wait a bit for Round 1 to process
        print("\n⏳ Waiting 30 seconds for Round 1 to process...")
        time.sleep(30)
        
        # Test Round 2
        test_round_2(task)
    
    print("\n🏁 Tests completed! Check your logs and webhook for results.")
    print("\n📝 Notes:")
    print("- Update TEST_SECRET to match your .env file")
    print("- Replace webhook.site URLs with your actual test webhook")
    print("- Check app_logs.log for detailed processing logs")
    print("- The actual GitHub repo creation may take a few minutes")
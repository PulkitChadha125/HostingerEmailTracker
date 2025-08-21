#!/usr/bin/env python3
"""
Test script for the email tracking system

This script tests the tracking endpoints and validates the system is working correctly.
"""

import requests
import hmac
import hashlib
import urllib.parse
import os
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def generate_test_token(email, campaign_idx, tracking_secret):
    """Generate a test tracking token"""
    token_data = f"{email}:{campaign_idx}"
    signature = hmac.new(
        tracking_secret.encode('utf-8'),
        token_data.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    return f"{token_data}.{signature}"

def test_health_endpoint(base_url):
    """Test the health check endpoint"""
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{base_url}/healthz")
        if response.status_code == 200 and response.json().get("ok"):
            print("✅ Health endpoint working")
            return True
        else:
            print(f"❌ Health endpoint failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health endpoint error: {e}")
        return False

def test_tracking_endpoint(base_url, email, campaign_idx, tracking_secret):
    """Test the tracking endpoint"""
    print(f"Testing tracking endpoint for {email} (campaign {campaign_idx})...")
    
    try:
        # Generate tracking token
        token = generate_test_token(email, campaign_idx, tracking_secret)
        
        # Build tracking URL
        tracking_url = f"{base_url}/o/{token}.png?c={campaign_idx}&e={urllib.parse.quote(email)}"
        
        # Make request
        response = requests.get(tracking_url)
        
        if response.status_code == 200:
            print("✅ Tracking endpoint working")
            print(f"   Response size: {len(response.content)} bytes")
            print(f"   Content-Type: {response.headers.get('content-type')}")
            return True
        else:
            print(f"❌ Tracking endpoint failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Tracking endpoint error: {e}")
        return False

def test_invalid_token(base_url):
    """Test with invalid token"""
    print("Testing invalid token...")
    
    try:
        invalid_url = f"{base_url}/o/invalid-token.png"
        response = requests.get(invalid_url)
        
        if response.status_code == 400:
            print("✅ Invalid token properly rejected")
            return True
        else:
            print(f"❌ Invalid token not properly handled: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Invalid token test error: {e}")
        return False

def main():
    # Get configuration from environment
    base_url = os.getenv("TRACKING_BASE_URL")
    tracking_secret = os.getenv("TRACKING_SECRET")
    
    if not base_url:
        print("❌ TRACKING_BASE_URL environment variable not set")
        print("Please set it to your tracking server URL (e.g., https://username.pythonanywhere.com)")
        return
    
    if not tracking_secret:
        print("❌ TRACKING_SECRET environment variable not set")
        print("Please set it to match your tracking server secret")
        return
    
    print("🧪 Email Tracking System Test")
    print("=" * 40)
    print(f"Base URL: {base_url}")
    print(f"Secret: {tracking_secret[:10]}...")
    print()
    
    # Test health endpoint
    if not test_health_endpoint(base_url):
        print("\n❌ Health check failed. Server may not be running.")
        return
    
    print()
    
    # Test tracking endpoint
    test_email = "test@example.com"
    test_campaign = 1
    
    if not test_tracking_endpoint(base_url, test_email, test_campaign, tracking_secret):
        print("\n❌ Tracking endpoint failed.")
        return
    
    print()
    
    # Test invalid token
    if not test_invalid_token(base_url):
        print("\n❌ Invalid token handling failed.")
        return
    
    print()
    print("🎉 All tests passed! Your tracking system is working correctly.")
    print()
    print("Next steps:")
    print("1. Use the tracking URLs in your email campaigns")
    print("2. Monitor opens using: python report_opens.py")
    print("3. Check the database for tracking data")

if __name__ == "__main__":
    main()

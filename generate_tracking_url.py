#!/usr/bin/env python3
"""
Email Tracking URL Generator

This script generates tracking URLs with HMAC validation for use in email campaigns.
"""

import hmac
import hashlib
import urllib.parse
import argparse
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def generate_tracking_url(base_url, email, campaign_idx, tracking_secret):
    """Generate a tracking URL with HMAC validation"""
    # Create token data
    token_data = f"{email}:{campaign_idx}"
    
    # Generate HMAC signature
    signature = hmac.new(
        tracking_secret.encode('utf-8'),
        token_data.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    # Create full token
    token = f"{token_data}.{signature}"
    
    # Build tracking URL
    tracking_url = f"{base_url}/o/{token}.png?c={campaign_idx}&e={urllib.parse.quote(email)}"
    
    return tracking_url

def main():
    parser = argparse.ArgumentParser(description="Generate email tracking URLs")
    parser.add_argument("--email", required=True, help="Email address to track")
    parser.add_argument("--campaign", type=int, required=True, help="Campaign index")
    parser.add_argument("--base-url", help="Base URL for tracking server")
    parser.add_argument("--secret", help="Tracking secret key")
    
    args = parser.parse_args()
    
    # Get values from arguments or environment
    base_url = args.base_url or os.getenv("TRACKING_BASE_URL")
    tracking_secret = args.secret or os.getenv("TRACKING_SECRET")
    
    if not base_url:
        print("Error: Base URL required. Set TRACKING_BASE_URL env var or use --base-url")
        return
    
    if not tracking_secret:
        print("Error: Tracking secret required. Set TRACKING_SECRET env var or use --secret")
        return
    
    try:
        tracking_url = generate_tracking_url(
            base_url=base_url,
            email=args.email,
            campaign_idx=args.campaign,
            tracking_secret=tracking_secret
        )
        
        print("Generated Tracking URL:")
        print(f"Email: {args.email}")
        print(f"Campaign: {args.campaign}")
        print(f"URL: {tracking_url}")
        
        # Also show the HTML img tag
        print("\nHTML Image Tag:")
        print(f'<img src="{tracking_url}" alt="" width="1" height="1" style="display:none;">')
        
    except Exception as e:
        print(f"Error generating tracking URL: {e}")

if __name__ == "__main__":
    main()

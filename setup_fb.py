import os
import requests
from dotenv import load_dotenv

def setup_facebook_token():
    print("--- SETHCON FB TOKEN SETUP ---")
    load_dotenv()
    
    app_id = os.getenv("FB_APP_ID")
    app_secret = os.getenv("FB_APP_SECRET")
    
    if not app_id or not app_secret:
        print("ERROR: FB_APP_ID or FB_APP_SECRET missing in .env")
        print("Please add them to your .env file first.")
        return

    print(f"Current App ID: {app_id}")
    short_lived_token = input("Enter your Short-lived PAGE Access Token (from Graph API Explorer): ").strip()
    
    if not short_lived_token:
        print("No token provided. Exiting.")
        return

    # 1. Exchange for Long-lived User Token (if needed, but usually we just want the Page Token)
    # Actually, the easiest way is to use the Page Access Token directly if it's already a Page token,
    # but to make it PERMANENT, we need to exchange the User token for a Long-lived User Token,
    # and THEN get the Page Token from /me/accounts.
    
    print("\nStep 1: Exchanging for Long-lived token...")
    exchange_url = "https://graph.facebook.com/v19.0/oauth/access_token"
    params = {
        "grant_type": "fb_exchange_token",
        "client_id": app_id,
        "client_secret": app_secret,
        "fb_exchange_token": short_lived_token
    }
    
    res = requests.get(exchange_url, params=params)
    data = res.json()
    
    if "error" in data:
        print(f"Error: {data['error']['message']}")
        return
        
    long_lived_token = data.get("access_token")
    print("SUCCESS: Long-lived token obtained.")
    
    # 2. Get Permanent Page Tokens
    print("\nStep 2: Fetching Permanent Page Access Tokens...")
    accounts_url = f"https://graph.facebook.com/v19.0/me/accounts?access_token={long_lived_token}"
    res = requests.get(accounts_url)
    accounts_data = res.json()
    
    if "data" in accounts_data:
        pages = accounts_data["data"]
        print(f"Found {len(pages)} pages.")
        for page in pages:
            print(f"\nPAGE NAME: {page['name']}")
            print(f"PAGE ID: {page['id']}")
            print(f"PERMANENT TOKEN: {page['access_token']}")
            print("-" * 30)
            
        print("\nACTION: Copy the PERMANENT TOKEN for 'SETHCON Technologies Corp.' and update FB_PAGE_ACCESS_TOKEN in your .env")
    else:
        print("No pages found for this token.")
        print(f"Debug: {accounts_data}")

if __name__ == "__main__":
    setup_facebook_token()

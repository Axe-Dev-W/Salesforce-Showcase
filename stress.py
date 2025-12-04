import random
import requests
import time
from simple_salesforce import Salesforce, SalesforceMalformedRequest
from faker import Faker

# --- 1. CONFIGURATION ---
CLIENT_ID     = 'client_id_here'
CLIENT_SECRET = 'client_secret_here'
SF_DOMAIN     = 'instance_url_here' 

# Standard storage cost per record is often calculated as 2KB (2048 bytes)
# This is an estimation; actual usage varies by object type.
BYTES_PER_RECORD = 2048 

def get_salesforce_client():
    """Authenticates and returns the Salesforce client."""
    print("⏳ Authenticating...")
    auth_url = f"https://{SF_DOMAIN}/services/oauth2/token"
    payload = {
        "grant_type": "client_credentials",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET
    }
    try:
        response = requests.post(auth_url, data=payload)
        response.raise_for_status()
        auth_data = response.json()
        return Salesforce(instance_url=auth_data['instance_url'], session_id=auth_data['access_token'])
    except Exception as e:
        print(f"❌ Auth Failed: {e}")
        return None

def check_limits(sf):
    """Queries the Limits API and prints current status."""
    print("\n--- 📊 CHECKING SALESFORCE LIMITS ---")
    limits = sf.limits()
    
    # 1. API Requests
    api_usage = limits.get('DailyApiRequests', {})
    print(f"API Requests:   {api_usage.get('Remaining', 0)} remaining out of {api_usage.get('Max', 0)}")

    # 2. Bulk API Batches
    bulk_usage = limits.get('DailyBulkApiBatches', {})
    print(f"Bulk Batches:   {bulk_usage.get('Remaining', 0)} remaining out of {bulk_usage.get('Max', 0)}")

    # 3. Data Storage (The one you will likely hit)
    storage = limits.get('DataStorageMB', {})
    max_storage = storage.get('Max', 0)
    remaining_storage = storage.get('Remaining', 0)
    
    print(f"Data Storage:   {remaining_storage} MB remaining out of {max_storage} MB")
    
    return remaining_storage

def generate_accounts(n):
    fake = Faker()
    accounts = []
    print(f"🏗️  Generating payload for {n} Accounts...")
    for _ in range(n):
        accounts.append({
            "Name": f"Stress Test - {fake.uuid4()}", # Unique generic names
            "Type": "Customer - Direct",
            "Description": "Bulk Data Load Stress Test Record" * 5 # Add some weight to the record
        })
    return accounts

def run_stress_test():
    sf = get_salesforce_client()
    if not sf: return

    # 1. Check Limits
    remaining_mb = check_limits(sf)
    
    if remaining_mb <= 0:
        print("❌ CRITICAL: You have NO storage left. Cannot run test.")
        return

    # 2. Calculate Safe Volume
    # Convert MB to Bytes, divide by approx 2KB per record
    # Note: 5MB limit is very small. 1 MB = 1024 * 1024 bytes.
    estimated_capacity = (remaining_mb * 1024 * 1024) / BYTES_PER_RECORD
    
    # Let's try to fill 50% of the remaining capacity to be safe, 
    # or 2000 records, whichever is smaller.
    target_count = min(int(estimated_capacity * 0.5), 2000)
    
    if target_count < 1:
        print("⚠️ Storage is too full to run a meaningful test.")
        return

    print(f"\n🚀 STARTING STRESS TEST: Attempting to insert {target_count} Accounts.")
    print(f"ℹ️  This should consume approx {target_count * 2 / 1024:.2f} MB of storage.")

    # 3. Generate Data
    data = generate_accounts(target_count)

    # 4. Perform Bulk Insert and Measure Time
    start_time = time.time()
    try:
        # Batch size 10,000 is default, but explicit here for clarity
        results = sf.bulk.Account.insert(data, batch_size=10000)
        
        duration = time.time() - start_time
        
        success_count = sum(1 for r in results if r['success'])
        fail_count = len(results) - success_count
        
        print(f"\n✅ Batch Complete in {duration:.2f} seconds.")
        print(f"   Success: {success_count}")
        print(f"   Failed:  {fail_count}")

        if fail_count > 0:
            print(f"   First Error: {results[0]['errors']}")

    except SalesforceMalformedRequest as e:
        print(f"\n❌ REQUEST ERROR: {e}")
        print("   This often means the payload format was wrong.")
        
    except Exception as e:
        print(f"\n❌ EXCEPTION HIT: {e}")
        if "STORAGE_LIMIT_EXCEEDED" in str(e):
            print("\n🚨 CONFIRMED: You hit the Salesforce Storage Limit!")

    # 5. Final Limit Check
    check_limits(sf)

if __name__ == "__main__":
    run_stress_test()
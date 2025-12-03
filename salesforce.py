import requests
import json
import random

# --- CONFIGURATION ---
DOMAIN = "domain" # e.g., orgfarm-s832...
CLIENT_ID = "client_id"
CLIENT_SECRET = "client_secret"
API_VERSION = "v60.0"

# 1. Authenticate (Client Credentials Flow)
print("Authenticating...")
auth_url = f"https://{DOMAIN}/services/oauth2/token"
payload = {
    "grant_type": "client_credentials",
    "client_id": CLIENT_ID,
    "client_secret": CLIENT_SECRET
}
response = requests.post(auth_url, data=payload)
access_token = response.json().get("access_token")

if not access_token:
    print("Auth Failed:", response.text)
    exit()

print("Authentication Successful.")

# 2. Generate Dummy Data
campaigns_to_create = []
statuses = ["Planned", "In Progress", "Completed", "Aborted"]
types = ["Conference", "Webinar", "Trade Show", "Public Relations"]

for i in range(20, 25): # Generate 50 records
    campaign = {
        "attributes": {"type": "Campaign", "referenceId": f"ref_{i}"},
        "Name": f"Auto-Seed Campaign #{i}",
        "Status": random.choice(statuses),
        "Type": random.choice(types),
        "BudgetedCost": random.randint(1000, 50000),
        "StartDate": "2025-06-01",
        "IsActive": True
    }
    campaigns_to_create.append(campaign)

# 3. Send to Salesforce (Composite Tree API)
url = f"https://{DOMAIN}/services/data/{API_VERSION}/composite/tree/Campaign/"
headers = {
    "Authorization": f"Bearer {access_token}",
    "Content-Type": "application/json"
}

print(f"Seeding {len(campaigns_to_create)} records...")
response = requests.post(url, headers=headers, json={"records": campaigns_to_create})

# 4. Result
if response.status_code == 201:
    print("Success! IDs created:")
    results = response.json()
    for res in results["results"]:
        print(f"- {res['id']}")
else:
    print("Error:", response.text)
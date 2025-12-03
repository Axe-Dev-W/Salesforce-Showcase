import random
import requests
from simple_salesforce import Salesforce
from faker import Faker
from datetime import datetime, timedelta

# --- 1. CONFIGURATION (Client Credentials) ---
CLIENT_ID     = 'client_id'
CLIENT_SECRET = 'client_secret'
SF_DOMAIN     = 'domain' 

# --- 2. AUTHENTICATION (The "Manual" Way) ---
print("Authenticating via Client Credentials...")

auth_url = f"https://{SF_DOMAIN}/services/oauth2/token"
payload = {
    "grant_type": "client_credentials",
    "client_id": CLIENT_ID,
    "client_secret": CLIENT_SECRET
}

# Get the token
response = requests.post(auth_url, data=payload)
auth_data = response.json()

if 'access_token' not in auth_data:
    raise Exception(f"Auth Failed: {auth_data.get('error_description')}")

access_token = auth_data['access_token']
instance_url = auth_data['instance_url']

print("Authentication Successful! Token acquired.")

# --- 3. INITIALIZE SIMPLE-SALESFORCE ---
# We inject the token directly, bypassing the library's login logic
fake = Faker()
sf = Salesforce(instance_url=instance_url, session_id=access_token)

print("Authenticated successfully.")

# How many records to seed?
NUM_ACCOUNTS = 10
NUM_CONTACTS = 20
NUM_LEADS = 15
NUM_CAMPAIGNS = 5
NUM_OPPORTUNITIES = 15
NUM_CASES = 10

# --- 2. HELPER FUNCTIONS ---

def create_campaigns(n):
    """Creates active campaigns to serve as sources for Opportunities/Leads."""
    campaigns = []
    types = ['Conference', 'Webinar', 'Trade Show', 'Email', 'Referral Program']
    statuses = ['Planned', 'In Progress', 'Completed']
    
    print(f"Generating {n} Campaigns...")
    for _ in range(n):
        c = {
            "Name": f"{fake.catch_phrase()} - {datetime.now().year}",
            "IsActive": True,
            "Type": random.choice(types),
            "Status": random.choice(statuses),
            "StartDate": str(fake.date_between(start_date='-1y', end_date='today')),
            "BudgetedCost": random.randint(1000, 50000)
        }
        campaigns.append(c)
    
    # Bulk create
    results = sf.bulk.Campaign.insert(campaigns)
    ids = [r['id'] for r in results if r['success']]
    print(f"Created {len(ids)} Campaigns.")
    return ids

def create_accounts(n):
    """Creates top-level Accounts (Parents to Contacts/Opps)."""
    accounts = []
    industries = ['Technology', 'Finance', 'Healthcare', 'Retail', 'Manufacturing']
    
    print(f"Generating {n} Accounts...")
    
    # --- 1. GENERATE DATA (This part was likely missing) ---
    for _ in range(n):
        a = {
            "Name": fake.company(),
            "Type": "Customer - Direct",
            "Industry": random.choice(industries),
            "BillingCity": fake.city(),
            "BillingCountry": "United States",
            "Phone": fake.phone_number(),
            "Website": fake.url()
        }
        accounts.append(a)
        
    print(f"Sending {len(accounts)} Accounts to Salesforce...")

    # --- 2. SEND DATA ---
    try:
        results = sf.bulk.Account.insert(accounts)
    except Exception as e:
        print(f"CRITICAL ERROR during insert: {e}")
        return []
    
    # --- 3. CHECK FOR ERRORS ---
    ids = []
    for i, res in enumerate(results):
        if res['success']:
            ids.append(res['id'])
        else:
            # This prints the specific reason why Salesforce rejected the record
            print(f"❌ Failed to create Account '{accounts[i]['Name']}': {res['errors']}")
            
    print(f"Successfully created {len(ids)} Accounts.")
    return ids

def create_contacts(n, account_ids):
    """Creates Contacts linked to the Accounts created above."""
    contacts = []
    
    print(f"Generating {n} Contacts linked to Accounts...")
    for _ in range(n):
        c = {
            "FirstName": fake.first_name(),
            "LastName": fake.last_name(),
            "Email": fake.email(),
            "Phone": fake.phone_number(),
            "AccountId": random.choice(account_ids) # Link to Schema Parent
        }
        contacts.append(c)
        
    results = sf.bulk.Contact.insert(contacts)
    ids = [r['id'] for r in results if r['success']]
    print(f"Created {len(ids)} Contacts.")
    return ids

def create_leads(n):
    """Creates Leads (Standalone, top of funnel)."""
    leads = []
    statuses = ['Open - Not Contacted', 'Working - Contacted', 'Closed - Converted']
    
    print(f"Generating {n} Leads...")
    for _ in range(n):
        l = {
            "FirstName": fake.first_name(),
            "LastName": fake.last_name(),
            "Company": fake.company(),
            "Email": fake.company_email(),
            "Status": random.choice(statuses)
        }
        leads.append(l)
        
    results = sf.bulk.Lead.insert(leads)
    ids = [r['id'] for r in results if r['success']]
    print(f"Created {len(ids)} Leads.")
    return ids

def create_opportunities(n, account_ids, campaign_ids):
    """Creates Opportunities linked to Accounts and Campaigns."""
    opps = []
    stages = ['Prospecting', 'Qualification', 'Proposal/Price Quote', 'Closed Won', 'Closed Lost']
    
    print(f"Generating {n} Opportunities...")
    for _ in range(n):
        o = {
            "Name": f"{fake.bs().title()} Deal",
            "AccountId": random.choice(account_ids), # Schema Relationship
            "CampaignId": random.choice(campaign_ids), # Schema Relationship
            "StageName": random.choice(stages),
            "CloseDate": str(fake.date_between(start_date='today', end_date='+6m')),
            "Amount": random.randint(5000, 250000),
            "Probability": random.randint(10, 90)
        }
        opps.append(o)
        
    results = sf.bulk.Opportunity.insert(opps)
    ids = [r['id'] for r in results if r['success']]
    print(f"Created {len(ids)} Opportunities.")
    return ids

def create_cases(n, account_ids, contact_ids):
    """Creates Cases linked to Accounts and Contacts."""
    cases = []
    origins = ['Phone', 'Email', 'Web']
    statuses = ['New', 'Working', 'Escalated']
    
    print(f"Generating {n} Support Cases...")
    for _ in range(n):
        acc_id = random.choice(account_ids)
        # Attempt to find a contact that belongs to this account (optional logic)
        # For simplicity, we assign a random contact, though in real life they should match.
        ct_id = random.choice(contact_ids) 
        
        c = {
            "Subject": f"Issue with {fake.word()}",
            "Description": fake.sentence(),
            "Status": random.choice(statuses),
            "Origin": random.choice(origins),
            "AccountId": acc_id,
            "ContactId": ct_id,
            "Priority": random.choice(['High', 'Medium', 'Low'])
        }
        cases.append(c)

    results = sf.bulk.Case.insert(cases)
    ids = [r['id'] for r in results if r['success']]
    print(f"Created {len(ids)} Cases.")
    return ids

# --- 3. EXECUTION FLOW ---

if __name__ == "__main__":
    try:
        # Step 1: Create Campaigns (Independent)
        camp_ids = create_campaigns(NUM_CAMPAIGNS)
        
        # Step 2: Create Accounts (Parent)
        acc_ids = create_accounts(NUM_ACCOUNTS)
        
        # Step 3: Create Contacts (Child of Account)
        contact_ids = create_contacts(NUM_CONTACTS, acc_ids)
        
        # Step 4: Create Leads (Independent)
        lead_ids = create_leads(NUM_LEADS)
        
        # Step 5: Create Opportunities (Child of Account & Campaign)
        if camp_ids and acc_ids:
            opp_ids = create_opportunities(NUM_OPPORTUNITIES, acc_ids, camp_ids)
            
        # Step 6: Create Cases (Child of Account & Contact)
        if acc_ids and contact_ids:
            case_ids = create_cases(NUM_CASES, acc_ids, contact_ids)
            
        print("\n--- Seeding Complete ---")
        print("Check your Salesforce 'Sales' App to see the new data.")
        
    except Exception as e:
        print(f"An error occurred: {e}")
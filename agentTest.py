import sys
import time
from agents import agent_client


def get_lead_ids(limit=3):
	"""Return up to `limit` most recent Lead Ids from the org."""
	try:
		q = f"SELECT Id, Name, Company FROM Lead ORDER BY CreatedDate DESC LIMIT {limit}"
		res = agent_client.sf.query(q)
		records = res.get('records', []) if isinstance(res, dict) else getattr(res, 'records', [])
		ids = [r.get('Id') for r in records if r.get('Id')]
		return ids
	except Exception as e:
		print("Error querying Leads:", e)
		return []


def test_agent_on_lead(lead_id: str) -> bool:
	"""Send a simple prompt with the leadId to the agent and assert we get a response."""
	try:
		print(f"\n--> Sending request to agent for Lead {lead_id}")
		# The Agentforce SDK expects (agent_name, user_message, session_id=None)
		# Include the lead id in the user message so the agent can look it up.
		user_msg = f"Please analyze lead with Id {lead_id} and return a score and next step."
		resp = agent_client.send_message(
			"LeadArchitect_Classic",
			user_msg,
		)
		print("Raw agent response:", resp)
		agent_text = None
		if isinstance(resp, dict):
			agent_text = resp.get('agent_response')
		assert agent_text, "Empty response from agent"
		print("Agent reply:", agent_text)
		return True
	except AssertionError as ae:
		print("Assertion failed:", ae)
		return False
	except Exception as e:
		print("Error calling agent:", e)
		return False


def main():
	lead_ids = get_lead_ids(3)
	if not lead_ids:
		print("No Lead records found. Create at least one Lead in the org and try again.")
		sys.exit(1)

	results = []
	for lid in lead_ids:
		ok = test_agent_on_lead(lid)
		results.append((lid, ok))
		time.sleep(1)

	print("\nTest results:")
	for lid, ok in results:
		print(f" - {lid}: {'PASS' if ok else 'FAIL'}")


if __name__ == '__main__':
	main()


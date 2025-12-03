# file: generate_apex_actions.py
from agent_sdk import Agentforce, Topic, Agent, Action, Input, Output
from agent_sdk.core.auth import DirectAuth

# Initialize authentication with session_id and instance_url
auth = DirectAuth(
    session_id="session_id_here",
    instance_url="instance_url_here"
)

agent_client = Agentforce(auth=auth)

print(f"✅ Connected to Agentforce")

# 1. Define the Topic: Lead Management
# Instructions provide the "brain" for the agent's reasoning engine.
lead_management_topic = Topic(
    name="LeadManagement",
    scope="Lead",
    description="Handles lead scoring, qualification, and routing logic based on CRM data.",
    instructions=[
        "Analyze the Lead's 'Description' and 'Notes' for sentiment and intent.",
        "Evaluate the 'Industry' and 'Title' fields against the Ideal Customer Profile (ICP).",
        "Assign a score between 0 and 100 based on fit and engagement.",
        "Determine the 'Next Best Action' (e.g., Call, Email, Nurture).",
        "Use the 'LeadScoringAction' tool to update the Lead record with the calculated Score and Status."
    ],
    actions=[]  # We will add actions after deploying the Apex code
)

# 2. Define the Agent Configuration
agent_config = Agent(
    name="LeadArchitect_Classic",
    company_name="Classic CRM",
    description="Autonomous agent for scoring and qualifying leads in Classic CRM.",
    topics=[lead_management_topic]
)

# Define an action for lead scoring
lead_scoring_action = Action(
    name="LeadScoringAction",
    description="An invocable method that accepts a Lead ID, a Score (Integer), and a Next Step (String). It updates the Lead record's 'Score__c' and 'Next_Step__c' fields.",
    inputs=[
        Input(name="leadId", description="The Lead record ID"),
        Input(name="score", description="The lead score (0-100)"),
        Input(name="nextStep", description="The next step for the lead")
    ],
    outputs=[
        Output(name="success", description="Whether the update was successful")
    ]
)

# Attach the action to the topic so the deployment metadata includes it
lead_management_topic.actions = [lead_scoring_action]
# Specify the Apex invocation target so the agent metadata links the action to the Apex method
# Some SDK tooling looks for either 'invocation_target' or 'invocationTarget'
try:
    setattr(lead_scoring_action, 'invocation_target', 'LeadScoringAction.invoke')
    setattr(lead_scoring_action, 'invocationTarget', 'LeadScoringAction.invoke')
except Exception:
    # If the Action model disallows new attributes, ignore — generator will default but may warn
    pass

# 3. Connect and Deploy the Agent
# This registers the agent configuration with the Agentforce infrastructure
try:
    created_agent = agent_client.create(agent_config)
    print(f"Success! Agent '{created_agent.get('name')}' created")
    # Deploy the dependent metadata (Apex class) along with the agent
    try:
        deploy_res = agent_client.deploy_agent(agent_config, dependent_metadata_dir="deploy_metadata")
        print("Deploy result:", deploy_res)
    except Exception as de:
        print("Error deploying dependent metadata:", de)
except Exception as e:
    print(f"Error creating agent: {e}")


# Optional: Generate Apex Code using GenAI
# Uncomment below if you have an OpenAI API key set
# print("\nGenerating Apex code for LeadScoringAction...")
# try:
#     apex_file = agent_client.create_apex_class(
#         topic=lead_management_topic,
#         action=lead_scoring_action,
#         output_dir="."
#     )
#     print(f"Generated Apex code saved to: {apex_file}")
# except Exception as e:
#     print(f"Error generating Apex code: {e}")

print("\n✅ Agent setup complete!")
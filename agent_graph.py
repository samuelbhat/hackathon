from langgraph.graph import StateGraph, START, END
from langchain_core.messages import HumanMessage
from os import getenv
from dotenv import load_dotenv
from agent_models import ClientHealthState
from llm import llm

from agents.usage_react_agent import usage_react_agent
from agents.jira_react_agent import jira_react_agent
from agents.heath_deep_agents import health_deep_agent
from agents.response_refinement_agent import response_refinement_agent
from agents.comprehensive_analysis_agent import comprehensive_analysis_agent



def company_selector_node(state: ClientHealthState):
    # Dynamic prompt based on user request
    user_prompt = state.get('user_prompt', '')
    prompt = f"""
    You are an intelligent agent that selects which clients/companies to analyze based on the user's specific request.
    
    User Request: {user_prompt}
    
    Available companies: Check company_data.json for company IDs (typically 1-3)
    
    Analyze the user's request and determine:
    1. Which companies are relevant to the query
    2. If the request is about specific companies, identify them
    3. If the request is general, select all relevant companies
    
    Return ONLY a JSON list of integers representing company IDs to analyze.
    Example: [1, 2, 3] or [1] or []
    """

    # Invoke LLM (could be LangChain agent)
    result = llm.invoke([HumanMessage(content=prompt)])

    import json
    try:
        selected_ids = json.loads(result.content)
        if not isinstance(selected_ids, list):
            selected_ids = []
    except:
            selected_ids = []

    return {"selected_company_ids": selected_ids}

def company_loader_node(state: ClientHealthState):
    import json

    with open("company_data.json") as f:
        data = json.load(f)

    selected_companies = [
        c for c in data["companies"]
        if c["company_id"] in state["selected_company_ids"]
    ]

    return {"company_data": selected_companies}


def usage_agent_node(state: ClientHealthState):
    import json
    from langchain_core.messages import HumanMessage
    
    # Dynamic prompt based on user request
    user_prompt = state.get('user_prompt', '')
    company_data = state.get('company_data', [])
    api_data = state.get('api_usage_data', {})
    
    # Build context about selected companies
    company_context = ""
    if company_data:
        company_names = [c.get('name', 'Unknown') for c in company_data]
        company_context = f"\n\nFocus on these companies: {', '.join(company_names)}"
    
    prompt = f"""Analyze the following API usage data based on the user's request: "{user_prompt}"
    
    Provide insights about:
    - Client usage patterns and trends
    - Activity levels and engagement
    - Any concerning signals or anomalies
    - Specific metrics relevant to the user's question
    {company_context}
    
    API Usage Data:
    {json.dumps(api_data, indent=2)}
    
    Tailor your analysis to directly address: {user_prompt}"""
    messages = [HumanMessage(content=prompt)]
    
    result = usage_react_agent.invoke({"messages": messages})
    # Extract output from agent result (create_agent returns a graph with messages in state)
    if isinstance(result, dict):
        if "messages" in result and result["messages"]:
            # Get the last message content
            last_message = result["messages"][-1]
            output = last_message.content if hasattr(last_message, "content") else str(last_message)
        elif "output" in result:
            output = result["output"]
        else:
            output = str(result)
    else:
        output = str(result)
    
    return {
        "usage_analysis": output
    }

def jira_agent_node(state: ClientHealthState):
    import json
    from langchain_core.messages import HumanMessage
    
    # Dynamic prompt based on user request
    user_prompt = state.get('user_prompt', '')
    company_data = state.get('company_data', [])
    jira_data = state.get('jira_data', {})
    
    # Build context about selected companies
    company_context = ""
    if company_data:
        company_names = [c.get('name', 'Unknown') for c in company_data]
        company_context = f"\n\nFocus on issues related to these companies: {', '.join(company_names)}"
    
    prompt = f"""Analyze the following Jira issues based on the user's request: "{user_prompt}"
    
    Provide insights about:
    - Issue severity and priority
    - Recurrence patterns
    - Unresolved risks and blockers
    - Trends and concerning patterns
    - Specific issues relevant to the user's question
    {company_context}
    
    Jira Data:
    {json.dumps(jira_data, indent=2)}
    
    Tailor your analysis to directly address: {user_prompt}"""
    messages = [HumanMessage(content=prompt)]
    
    result = jira_react_agent.invoke({"messages": messages})
    # Extract output from agent result (create_agent returns a graph with messages in state)
    if isinstance(result, dict):
        if "messages" in result and result["messages"]:
            # Get the last message content
            last_message = result["messages"][-1]
            output = last_message.content if hasattr(last_message, "content") else str(last_message)
        elif "output" in result:
            output = result["output"]
        else:
            output = str(result)
    else:
        output = str(result)
    
    return {
        "jira_analysis": output
    }   

def health_node(state: ClientHealthState):
    from langchain_core.messages import HumanMessage
    
    user_prompt = state.get('user_prompt', '')
    company_data = state.get('company_data', [])
    usage_analysis = state.get('usage_analysis', 'No usage analysis available')
    jira_analysis = state.get('jira_analysis', 'No Jira analysis available')
    
    # Build company context
    company_info = ""
    if company_data:
        company_list = []
        for c in company_data:
            company_list.append(f"{c.get('name', 'Unknown')} (ID: {c.get('company_id', 'N/A')})")
        company_info = f"\n\nCompanies being analyzed:\n" + "\n".join(f"- {c}" for c in company_list)
    
    input_text = f"""User's Original Request: "{user_prompt}"
    {company_info}
    
    Usage Analysis Results:
    {usage_analysis}

    JIRA Analysis Results:
    {jira_analysis}

    Based on the above analysis, synthesize the information for each client and provide:
    1. Risk factor classification (high/medium/low) for each client
    2. Churn probability (0-100) for each client
    3. Usage health score (0-100) for each client
    4. Key concerns for each client
    5. Specific actionable recommendations for each client
    
    Focus on the risk assessment framework and provide data-driven insights.
    """
    
    result = health_deep_agent.invoke({"messages": [HumanMessage(content=input_text)]})
    
    # Extract output from agent result (create_deep_agent returns a graph with messages in state)
    if isinstance(result, dict):
        if "messages" in result and result["messages"]:
            # Get the last message content
            last_message = result["messages"][-1]
            output = last_message.content if hasattr(last_message, "content") else str(last_message)
        elif "output" in result:
            output = result["output"]
        else:
            output = str(result)
    else:
        output = str(result)
    
    return {
        "final_health_report": output
    }

def comprehensive_analysis_node(state: ClientHealthState):
    """Produces the final comprehensive JSON analysis"""
    import json
    from langchain_core.messages import HumanMessage
    
    user_prompt = state.get('user_prompt', '')
    usage_analysis = state.get('usage_analysis', 'No usage analysis available')
    jira_analysis = state.get('jira_analysis', 'No Jira analysis available')
    health_report = state.get('final_health_report', 'No health report available')
    api_usage_data = state.get('api_usage_data', {})
    jira_data = state.get('jira_data', {})
    
    # Prepare comprehensive prompt with all data
    analysis_prompt = f"""User's Request: "{user_prompt}"

## Dataset 1: 12-Week Client Usage Data
{json.dumps(api_usage_data, indent=2)}

## Dataset 2: 12-Week JIRA Bug Tickets
{json.dumps(jira_data, indent=2)}

## Usage Analysis Results:
{usage_analysis}

## JIRA Analysis Results:
{jira_analysis}

## Health Assessment Results:
{health_report}

## Your Task:

Analyze EACH client from the usage data and produce a comprehensive JSON analysis.

For each client, you must:
1. Calculate total usage count (sum all activities across all 12 weeks)
2. Identify active modules (which modules did they use?)
3. Find most/least used modules (rank by usage count)
4. Determine usage trend (increasing/decreasing/stable/inactive) over 12 weeks
5. Calculate trend percentage (positive for increase, negative for decrease)
6. Count weeks active (out of 12)
7. Match JIRA tickets to clients (using customfield_10159 or client name in description)
8. Calculate usage health score (0-100)
9. Determine risk factor (high/medium/low) and churn probability (0-100)
10. List key concerns and actionable recommendations

## CRITICAL: Output Format

Return ONLY a valid JSON array. No markdown, no explanation, just the JSON.

Each client object must have this EXACT structure:

[
  {{
    "client_name": "Client Name from data",
    "risk_factor": "high" | "medium" | "low",
    "churn_probability": <number 0-100>,
    "total_usage_count": <number>,
    "total_modules_used": <number>,
    "active_modules": ["list", "of", "modules", "used"],
    "most_used_modules": [
      {{"name": "Module Name", "count": <number>}}
    ],
    "least_used_modules": ["modules", "with", "low", "usage"],
    "usage_trend": "increasing" | "decreasing" | "stable" | "inactive",
    "trend_percentage": <number, positive for increase, negative for decrease>,
    "weeks_active": <number out of 12>,
    "bug_tickets_affecting": [
      {{"key": "TICKET-123", "summary": "brief summary", "priority": "High/Medium/Low", "status": "status"}}
    ],
    "usage_health_score": <number 0-100>,
    "key_concerns": ["list", "of", "main", "concerns"],
    "recommendations": ["actionable", "recommendations"],
    "summary": "2-3 sentence analysis summary"
  }}
]

Analyze ALL clients in the usage data. Return the complete JSON array.
"""
    
    result = comprehensive_analysis_agent.invoke({"messages": [HumanMessage(content=analysis_prompt)]})
    
    # Extract output from agent result
    if isinstance(result, dict):
        if "messages" in result and result["messages"]:
            last_message = result["messages"][-1]
            output = last_message.content if hasattr(last_message, "content") else str(last_message)
        elif "output" in result:
            output = result["output"]
        else:
            output = str(result)
    else:
        output = str(result)
    
    # Try to parse JSON from output (might be wrapped in markdown)
    try:
        # Remove markdown code blocks if present
        if "```json" in output:
            output = output.split("```json")[1].split("```")[0].strip()
        elif "```" in output:
            output = output.split("```")[1].split("```")[0].strip()
        
        # Parse JSON to validate
        parsed_json = json.loads(output)
        # If successful, return as JSON string
        output = json.dumps(parsed_json, indent=2)
    except:
        # If parsing fails, return as-is (might need refinement)
        pass
    
    return {
        "comprehensive_analysis": output
    }

def response_refinement_node(state: ClientHealthState):
    """Refines the final output to be user-friendly and directly addresses the user's query"""
    from langchain_core.messages import HumanMessage
    
    user_prompt = state.get('user_prompt', '')
    comprehensive_analysis = state.get('comprehensive_analysis', '')
    health_report = state.get('final_health_report', 'No analysis available')
    
    # Prefer comprehensive analysis if available, otherwise use health report
    analysis_data = comprehensive_analysis if comprehensive_analysis else health_report
    
    refinement_prompt = f"""User's Original Question: "{user_prompt}"

    Comprehensive Analysis (JSON format):
    {analysis_data}

    Your task:
    1. If the analysis is in JSON format, present it in a clear, readable format
    2. Create a professional response that directly answers: "{user_prompt}"
    3. Format it nicely with proper structure (sections, bullet points, tables if needed)
    4. Ensure it's concise but comprehensive
    5. Make it actionable and user-friendly
    6. Focus on what the user specifically asked about
    7. Highlight key risk factors and recommendations prominently

    The response should be ready to send directly to the user.
    If the analysis contains JSON data, format it in a human-readable way while preserving all important information.
    """
    
    result = response_refinement_agent.invoke({"messages": [HumanMessage(content=refinement_prompt)]})
    
    # Extract output from agent result
    if isinstance(result, dict):
        if "messages" in result and result["messages"]:
            last_message = result["messages"][-1]
            output = last_message.content if hasattr(last_message, "content") else str(last_message)
        elif "output" in result:
            output = result["output"]
        else:
            output = str(result)
    else:
        output = str(result)
    
    return {
        "final_response": output
    }





graph = StateGraph(ClientHealthState)

graph.add_node("select_companies", company_selector_node)
graph.add_node("load_companies", company_loader_node)
graph.add_node("usage_agent_node", usage_agent_node)
graph.add_node("jira_agent_node", jira_agent_node)
graph.add_node("health_node", health_node)
graph.add_node("comprehensive_analysis", comprehensive_analysis_node)
graph.add_node("response_refinement", response_refinement_node)

graph.add_edge(START, "select_companies")
graph.add_edge("select_companies", "load_companies")
graph.add_edge("load_companies", "usage_agent_node")
graph.add_edge("usage_agent_node", "jira_agent_node")
graph.add_edge("jira_agent_node", "health_node")
graph.add_edge("health_node", "comprehensive_analysis")
graph.add_edge("comprehensive_analysis", "response_refinement")
graph.add_edge("response_refinement", END)



# Compile the graph
app = graph.compile()

# Function to load data files
def load_data_files():
    """Load API usage and Jira data from JSON files"""
    import json
    import os
    
    api_usage_data = {}
    jira_data = {}
    
    api_path = "api_usage.json"
    jira_path = "jira_data.json"
    
    if os.path.exists(api_path):
        with open(api_path) as f:
            try:
                api_usage_data = json.load(f)
            except:
                api_usage_data = {}
    
    if os.path.exists(jira_path):
        with open(jira_path) as f:
            try:
                jira_data = json.load(f)
            except:
                jira_data = {}
    
    return api_usage_data, jira_data

# Function to invoke the graph with a user prompt
def process_user_query(user_prompt: str):
    """Process a user query through the agent graph"""
    from langchain_core.messages import HumanMessage
    
    # Load data files
    api_usage_data, jira_data = load_data_files()
    
    # Create initial state
    state_input = {
        "user_prompt": user_prompt,
        "messages": [HumanMessage(content=user_prompt)],
        "selected_company_ids": [],
        "company_data": [],
        "api_usage_data": api_usage_data,
        "jira_data": jira_data,
        "tools_input": {},
        "tools_output": {},
        "agent_signals": {},
        "usage_analysis": None,
        "jira_analysis": None,
        "final_health_report": None,
        "comprehensive_analysis": None,
        "final_response": None
    }
    
    # Invoke the graph
    result = app.invoke(state_input)
    
    # Return comprehensive analysis if available, otherwise refined response, otherwise health report
    if result.get("comprehensive_analysis"):
        return result.get("comprehensive_analysis")
    elif result.get("final_response"):
        return result.get("final_response")
    elif result.get("final_health_report"):
        return result.get("final_health_report")
    else:
        return "No response generated"


from typing import TypedDict, List, Dict, Any, Optional
from langchain_core.messages import BaseMessage

class ClientHealthState(TypedDict):
    user_prompt: str
    messages: List[BaseMessage]                  # Messages for agent communication

    selected_company_ids: List[int]              # IDs chosen by selector agent
    company_data: List[Dict[str, Any]]           # loaded from JSON

    api_usage_data: Dict[str, Any]               # API usage JSON
    jira_data: Dict[str, Any]                    # Jira / bug JSON

    tools_input: Dict[str, Any]                  # optional: what we pass to each tool
    tools_output: Dict[str, Any]                 # optional: output of each tool

    agent_signals: Dict[str, str]                # usage, jira, etc.
    usage_analysis: Optional[str]                # Usage analysis results
    jira_analysis: Optional[str]                 # Jira analysis results
    final_health_report: Optional[str]            # Raw health report
    comprehensive_analysis: Optional[str]         # Comprehensive JSON analysis
    final_response: Optional[str]                 # Refined user-friendly response
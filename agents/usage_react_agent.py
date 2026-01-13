from langchain.agents import create_agent
from llm import llm
# from utils import client_information_tool

# ---- Tools (placeholder) ----
# def analyze_api_usage(data: str) -> str:
#     """
#     Analyze API usage logs and return insights.
#     """
#     return f"Analyzed API usage data: {data}"

# tools = [
#     {
#         "name": "analyze_api_usage",
#         "func": analyze_api_usage,
#         "description": "Analyze API usage logs"
#     },
#     client_information_tool
# ]

from prompts.varicon_context import VARICON_PLATFORM_CONTEXT, RISK_ASSESSMENT_FRAMEWORK, CRITICAL_INSTRUCTIONS

# ---- Prompt ----
USAGE_PROMPT = f"""
You are an expert Customer Success and Retention Analyst for Varicon, a civil construction SaaS platform.
Your role is to analyze client usage data to identify churn risk and provide actionable insights.

{VARICON_PLATFORM_CONTEXT}

{RISK_ASSESSMENT_FRAMEWORK}

{CRITICAL_INSTRUCTIONS}

## Your Analysis Task for Usage Data:

When analyzing 12-week client usage data, you must:

1. **Calculate Total Usage**: Sum all activities across all 12 weeks for each client
2. **Identify Active Modules**: Which modules did each client actually use?
3. **Find Most/Least Used**: Rank modules by usage count for each client
4. **Determine Trend**: Compare usage over the 12 weeks period - is usage increasing, decreasing, or stable?
   - Calculate average usage across all 12 weeks
   - Identify if usage is less than 50% of the average (RISK SIGNAL)
   - Check for significant decline over multiple weeks (not just one week)
5. **Module Breadth Analysis**: Count how many modules are actively used
   - 4+ modules = stable engagement
   - Less than 4 modules = unstable engagement (RISK SIGNAL)
6. **Engagement Pattern**: Identify if usage is:
   - Regular daily usage (HEALTHY)
   - Sporadic bursts (MEDIUM RISK)
   - Complete inactivity (HIGH RISK)

## Output Format:
Provide detailed analysis for each client including:
- Total usage count across 12 weeks
- List of active modules
- Most used and least used modules
- Usage trend (increasing/decreasing/stable/inactive)
- Trend percentage (positive for increase, negative for decrease)
- Weeks active (out of 12)
- Module breadth assessment
- Engagement pattern classification
- Key concerns based on usage patterns

Think step by step and provide comprehensive insights.
"""


# ---- ReAct Agent ----
usage_react_agent = create_agent(
    model=llm,
    system_prompt=USAGE_PROMPT
)


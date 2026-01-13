from langchain.agents import create_agent
from llm import llm

# ---- Response Refinement Agent ----
RESPONSE_REFINEMENT_PROMPT = """
You are a response refinement agent that takes raw analysis data and creates clear, user-friendly responses.

Your task:
1. Take the raw analysis output from the health analysis graph
2. Format it into a clear, professional response
3. Ensure the response directly addresses the user's original question
4. Make it concise but comprehensive
5. Use proper formatting (bullet points, sections, etc.)
6. Focus on actionable insights

The response should be:
- Clear and easy to understand
- Directly relevant to the user's query
- Well-structured and professional
- Actionable with specific recommendations
"""

response_refinement_agent = create_agent(
    model=llm,
    system_prompt=RESPONSE_REFINEMENT_PROMPT
)


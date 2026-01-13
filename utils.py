# from langchain.tools import tool
# import json

# def get_client_from_json(company_id: int):
#     with open("company_data.json") as f:
#         data = json.load(f)
#     company = next((c for c in data["companies"] if c["company_id"] == company_id), None)
#     return company or {"error": "Company not found"}

# client_information_tool = Tool(
#     name="get_cllient_info",
#     func=get_client_from_json,
#     description="Fetch client information from JSON file"
# )

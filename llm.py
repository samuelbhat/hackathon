from langchain_google_genai import ChatGoogleGenerativeAI
from os import getenv
from dotenv import load_dotenv
load_dotenv()

google_api_key=getenv("GOOGLE_API_KEY")

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    google_api_key=google_api_key,
)


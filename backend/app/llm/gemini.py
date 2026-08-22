import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def generate_response(user_input: str) -> str:
    """
    Send user input to Gemini and return the generated response.
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=user_input
    )

    return response.text
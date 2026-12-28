
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

def get_temperature(machine_id: str) -> float:
    """Returns the current temperature of a machine in Celsius."""

    temperatures = {
        "M01": 95.0,
        "M02": 65.0,
        "M03": 72.0
    }

    print(f"Tool called for machine: {machine_id}")

    return temperatures[machine_id]

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="What is the current temperature of machine M01?",
    config=types.GenerateContentConfig(
        tools=[get_temperature]
    )
)

print(response.text)

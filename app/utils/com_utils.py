import re
from dotenv import load_dotenv
import asyncio
import os
from langchain_google_genai import ChatGoogleGenerativeAI


load_dotenv()

# Load API key from environment
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

def extract_specialty(text):
    # List of specialties supported
    specialties = [
        "Cardiology",
        "Dermatology",
        "Neurology",
        "Orthopedics",
        "Pediatrics",
    ]
    text_lower = text.lower()
    for specialty in specialties:
        if specialty.lower() in text_lower:
            return specialty
    # Optional: Regular expression to catch common variants
    pattern = r"(cardiolog(?:ist|y)|dermatolog(?:ist|y)|neurolog(?:ist|y)|orthopedic(?:ian|s)|pediatric(?:ian|s))"
    match = re.search(pattern, text_lower)
    if match:
        # Normalize to singular specialty name if needed
        word = match.group(0)
        for specialty in specialties:
            if specialty.lower().startswith(word[:6]):
                return specialty
    return None

def llm():
    """Initialize and return the LLM instance."""
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.5,
        api_key=GEMINI_API_KEY
    )
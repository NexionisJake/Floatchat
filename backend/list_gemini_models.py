import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables from the .env file in the parent directory
dotenv_path = os.path.join(os.path.dirname(__file__), '..', 'read files', '.env')
load_dotenv(dotenv_path=dotenv_path)

def list_gemini_models():
    """
    Lists all available Gemini models using the Google Generative AI API key
    provided in the .env file.
    """
    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        print("Error: GOOGLE_API_KEY not found in .env file.")
        print("Please add your Google API key to .env file: GOOGLE_API_KEY=\"your_actual_api_key_here\"")
        return

    genai.configure(api_key=api_key)

    print("Available Gemini Models:")
    print("-----------------------")
    for m in genai.list_models():
        if "generateContent" in m.supported_generation_methods:
            print(f"- {m.name}")

if __name__ == "__main__":
    list_gemini_models()

import os
import requests
import uuid
import base64
from groq import Groq
from tavily import TavilyClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize clients
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
STABILITY_API_KEY = os.getenv("STABILITY_API_KEY")

groq_client = Groq(api_key=GROQ_API_KEY)
tavily_client = TavilyClient(api_key=TAVILY_API_KEY)

def groq_call(prompt):
    """Calls the Groq API with the given prompt. Uses a fallback model if rate limited."""
    models = ["llama-3.1-8b-instant", "llama3-8b-8192", "mixtral-8x7b-32768"]
    
    for model in models:
        try:
            completion = groq_client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a world-class startup consultant. Be concise. Use bullet points."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.6,
                max_tokens=1024,
            )
            return completion.choices[0].message.content
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg:
                print(f"Rate limit hit for {model}, trying next model...")
                continue
            return f"Error: {error_msg}"
            
    return "Error: All AI models are currently busy due to high demand. Please try again in a few minutes."

def tavily_search(query):
    """Performs a web search using Tavily API."""
    try:
        response = tavily_client.search(query=query, search_depth="advanced")
        return response
    except Exception as e:
        return f"Error calling Tavily: {str(e)}"

def generate_image(prompt):
    """Generates an image using Stability AI API Ultra and returns the image as base64."""
    try:
        # Stability AI Ultra API endpoint
        url = "https://api.stability.ai/v2beta/stable-image/generate/ultra"
        
        headers = {
            "authorization": f"Bearer {STABILITY_API_KEY}",
            "accept": "image/*"
        }
        
        # Files for the multipart request
        files = {
            "prompt": (None, prompt),
            "output_format": (None, "webp")
        }
        
        print(f"Calling Stability AI with prompt: {prompt}")
        response = requests.post(url, headers=headers, files=files)
        
        if response.status_code == 200:
            # Convert binary content to base64 string
            base64_image = base64.b64encode(response.content).decode('utf-8')
            return f"data:image/webp;base64,{base64_image}"
        else:
            print(f"Stability AI Error: {response.status_code} - {response.text}")
            return f"Error: Stability AI failed with status {response.status_code}"
    except Exception as e:
        print(f"Stability AI Exception: {str(e)}")
        return f"Error: {str(e)}"

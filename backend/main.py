import os
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List

from agents import (
    market_agent, competitor_agent, psychology_agent, 
    risk_agent, branding_agent, growth_agent, 
    workflow_agent, references_agent
)
from services import generate_image
from database import save_history, get_history, delete_history_item, clear_all_history

app = FastAPI(title="MarketMind AI API")

# Enable CORS for frontend interaction
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount the frontend generated images directory (kept for legacy but image is base64 now)
frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
generated_dir = os.path.join(frontend_dir, "generated")
if not os.path.exists(generated_dir):
    os.makedirs(generated_dir, exist_ok=True)

app.mount("/generated", StaticFiles(directory=generated_dir), name="generated")

class AnalyzeRequest(BaseModel):
    startup_idea: str

class ImageRequest(BaseModel):
    prompt: str

@app.post("/analyze")
async def analyze_idea(request: AnalyzeRequest):
    """Orchestrates the analysis flow."""
    idea = request.startup_idea
    
    if not idea:
        raise HTTPException(status_code=400, detail="Startup idea is required")
    
    import time
    try:
        # Run agents with small delays to avoid RPM rate limits
        market = market_agent(idea)
        time.sleep(0.5)
        competitor = competitor_agent(idea)
        time.sleep(0.5)
        psychology = psychology_agent(idea)
        time.sleep(0.5)
        risk = risk_agent(idea)
        time.sleep(0.5)
        branding = branding_agent(idea)
        time.sleep(0.5)
        growth = growth_agent(idea)
        time.sleep(0.5)
        workflow = workflow_agent(idea)
        time.sleep(0.5)
        references = references_agent(idea)
        
        # Combine results
        response_data = {
            "market_analysis": market,
            "competitor_insights": competitor,
            "customer_psychology": psychology,
            "risk_analysis": risk,
            "branding_suggestions": branding,
            "growth_opportunities": growth,
            "business_workflow": workflow,
            "references": references
        }
        
        # Save to database
        save_history(idea, json.dumps(response_data))
        
        return response_data
    except Exception as e:
        print(f"Error in /analyze: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/history")
async def fetch_history():
    """Returns the history of previous analyses."""
    try:
        return get_history()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/history/{item_id}")
async def delete_item(item_id: int):
    """Deletes a single history item."""
    try:
        delete_history_item(item_id)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/history")
async def clear_history():
    """Clears all history."""
    try:
        clear_all_history()
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-image")
async def create_image(request: ImageRequest):
    """Generates a high-quality, professional, market-ready startup logo."""
    try:
        # Generate a premium startup-style prompt dynamically based on the user's specific request
        startup_idea = request.prompt
        enhanced_prompt = (
            f"High-quality, professional, market-ready startup logo for '{startup_idea}'. "
            "Modern, minimal, and premium corporate style. Tech startup scalable brand identity. "
            "Clean readable typography, abstract symbolic icon, professional blue and grey color palette. "
            "Style inspired by Stripe and OpenAI. Flat elegant design, 8k resolution, professional business branding."
        )
        
        image_data = generate_image(enhanced_prompt)
        
        if image_data.startswith("Error"):
             return {"success": False, "error": image_data}
             
        return {"success": True, "image": image_data}
    except Exception as e:
        return {"success": False, "error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
